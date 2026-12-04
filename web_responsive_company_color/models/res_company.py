from odoo import models


class ResCompany(models.Model):
    _inherit = "res.company"

    # For customizations of new web elements included
    # under _get_scss_template to take effect, one need
    # to handle migration to invoke post_init_hook()
    def _get_scss_template(self, values):
        uninstall_scss = self._context.get("uninstall_scss", False)
        scss_template = [super()._get_scss_template(values)]
        if not uninstall_scss:
            if color_navbar_bg := values.get("color_navbar_bg"):
                scss_template.append(f"""
                :root .o_grid_apps_menu[data-theme=community] {{
                    --app-menu-background: url('/web_responsive/static/src/img/home-menu-bg-overlay.svg'), linear-gradient( to bottom, {color_navbar_bg}, #{{desaturate(lighten({color_navbar_bg}, 20%), 15)}}) !important;
                }}
                """)
        return "\n".join(scss_template) or "// No Web Company Color SCSS Content\n"
