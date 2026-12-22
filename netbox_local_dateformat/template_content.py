from netbox.plugins import PluginTemplateExtension


class TypedDateCheck(PluginTemplateExtension):
    """
    A small script on every page that checks dates typed into date pickers.
    models=None because head() is only offered for every page; the script
    does nothing on pages without date pickers.
    """
    def head(self):
        return self.render('netbox_local_dateformat/inc/head.html')


template_extensions = [TypedDateCheck]
