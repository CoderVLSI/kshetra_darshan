"""Present-day Pandua monuments; exact ancient Shrinkhala shrine unresolved."""
from pandua_present_day import build
from present_day_sites import finish
from surface_detail import prepare_scene

build()
if __name__ == '__main__' and not globals().get('DEFER_GLB_EXPORT', False):
    prepare_scene()
    finish('pradyumna_shrinkhala')
