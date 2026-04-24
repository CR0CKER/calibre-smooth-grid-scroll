from calibre.customize import InterfaceActionBase


class SmoothGridScrollBase(InterfaceActionBase):

    name                = 'Smooth Grid Scroll'
    description         = 'Smoother mouse-wheel scrolling in the library cover grid view on Linux.'
    supported_platforms = ['linux']
    author              = 'CR0CKER'
    version             = (1, 0, 0)
    minimum_calibre_version = (5, 0, 0)

    actual_plugin = 'calibre_plugins.smooth_grid_scroll.main:SmoothGridScrollAction'
