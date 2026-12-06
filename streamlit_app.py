"""Public Streamlit entry point. Its component can only query generated synthetic data."""
from hashlib import sha256
from pathlib import Path
import re
from secrets import token_bytes
import sys
from tempfile import TemporaryDirectory
from threading import Lock
from urllib.parse import urlsplit
from zipfile import ZipFile

from fastapi.testclient import TestClient
import streamlit as st
from streamlit.components.v1 import declare_component


READ_ROUTES = frozenset(f"/api/{name}" for name in (
    "health", "filters", "methodology", "overview", "trends", "incoming", "outgoing",
    "internal", "origin-destination", "geography", "family", "quality", "import/history",
))
ARCHIVE = Path(__file__).with_name("ppma_public.zip")


@st.cache_resource(show_spinner="Menyiapkan data sintetis PPMA…")
def setup(bundle_hash):
    scratch = TemporaryDirectory(prefix="ppma-public-")
    root = Path(scratch.name)
    with ZipFile(ARCHIVE) as bundle:
        for name in bundle.namelist():
            if not re.fullmatch(r"(?:viewer/(?:_astro/)?|ppma/)[A-Za-z0-9_.-]+", name):
                raise ValueError("Unexpected demo build artifact")
        bundle.extractall(root)
    sys.path.insert(0, str(root))
    from ppma import synthetic
    from ppma.api import create_app

    periods = tuple(key for key in synthetic.COVERAGE if key < "2026-12")
    synthetic.CATALOG = tuple(dict.fromkeys((*synthetic.CATALOG, *periods)))
    app = create_app(":memory:", continuous_dummy=True, identity_key=token_bytes(32), public_read_only=True)
    client = TestClient(app, raise_server_exceptions=False)
    client.__enter__()
    try:
        store = app.state.store
        for source in (*periods, synthetic.REVISION):
            preview = store.preview(source)
            store.approve(preview["preview_id"], allow_revision=source == synthetic.REVISION)
    except BaseException:
        client.__exit__(*sys.exc_info())
        scratch.cleanup()
        raise
    return scratch, client, Lock(), root / "viewer"


def answer(client, lock, path):
    if not isinstance(path, str) or len(path) > 1000:
        return {"status": 400, "body": {"code": "INVALID_REQUEST"}}
    try:
        parsed = urlsplit(path)
    except ValueError:
        return {"status": 400, "body": {"code": "INVALID_REQUEST"}}
    if parsed.scheme or parsed.netloc or parsed.fragment or parsed.path not in READ_ROUTES:
        return {"status": 403, "body": {"code": "PUBLIC_DEMO_READ_ONLY"}}
    with lock:
        result = client.get(path)
    if result.status_code != 200:
        return {"status": result.status_code, "body": {"code": "QUERY_UNAVAILABLE"}}
    return {"status": 200, "body": result.json()}


def main():
    st.set_page_config(page_title="PPMA · Mobilitas Pringsewu", layout="wide")
    st.html("""<style>
      [data-testid="stMainBlockContainer"]{padding:2.65rem 0 0;max-width:none}
      iframe[title$=".ppma_readonly"]{height:calc(100dvh - 2.65rem)!important;width:100%}
    </style>""")
    _, client, lock, viewer = setup(sha256(ARCHIVE.read_bytes()).hexdigest())
    render = declare_component("ppma_readonly", path=str(viewer))
    previous = st.session_state.get("public_reply")
    request = render(key="ppma_readonly", reply=previous, default=None)
    if not isinstance(request, dict):
        return
    batch_id, paths = request.get("id"), request.get("paths")
    if (not isinstance(batch_id, str) or not re.fullmatch(r"[0-9a-f-]{36}", batch_id)
            or (previous and previous["id"] == batch_id)):
        return
    if not isinstance(paths, list) or not 1 <= len(paths) <= 12:
        return
    st.session_state["public_reply"] = {"id": batch_id, "results": [answer(client, lock, path) for path in paths]}
    st.rerun()


if __name__ == "__main__":
    main()
