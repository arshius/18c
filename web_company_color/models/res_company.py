# Copyright 2019 Alexandre Díaz <dev@redneboa.es>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
import base64
import re
from colorsys import hls_to_rgb, rgb_to_hls

from odoo import api, fields, models, tools
from odoo.http import request

from odoo.addons.base.models.assetsbundle import CompileError, ScssStylesheetAsset

from ..utils import convert_to_image, image_to_rgb, n_rgb_to_hex

URL_BASE = "/web_company_color/static/src/scss/"
URL_SCSS_GEN_TEMPLATE = URL_BASE + "custom_colors.%d.gen.scss"


class ResCompany(models.Model):
    _inherit = "res.company"

    def _get_scss_template(self, values):
        color_scheme = []

        navbar_scheme = []
        if color_navbar_bg := values.get("color_navbar_bg"):
            navbar_scheme.append(f"""
            --NavBar-entry-backgroundColor: {color_navbar_bg};
            """)

        if color_navbar_border_bottom := values.get("color_navbar_border_bottom"):
            navbar_scheme.append(f"""
            --app-navbar-border-bottom-color: 1px solid {color_navbar_border_bottom};
            """)

        if color_navbar_text := values.get("color_navbar_text"):
            navbar_scheme.append(f"""
            --NavBar-entry-color: {color_navbar_text};
            --NavBar-entry-color--hover: #fff;
            """)

        if color_navbar_bg_hover := values.get("color_navbar_bg_hover"):
            navbar_scheme. append(f"""
            --NavBar-entry-backgroundColor--hover: {color_navbar_bg_hover};
            """)

        link_scheme = []
        if color_link_text := values.get("color_link_text"):
            link_scheme.append(f"""
            --app-link-text-color: {color_link_text};
            """)

        if color_link_text_hover := values.get("color_link_text_hover"):
            link_scheme.append(f"""
            --app-link-text-color-hover: {color_link_text_hover};
            """)

        button_scheme = []
        if color_button_bg := values.get("color_button_bg"):
            button_scheme.append(f"""
            --app-button-bg-color: {color_button_bg};
            """)

        if color_button_text := values.get("color_button_text"):
            button_scheme.append(f"""
            --app-button-text-color: {color_button_text};
            """)

        if color_button_bg_hover := values.get("color_button_bg_hover"):
            button_scheme.append(f"""
            --app-button-bg-color-hover: {color_button_bg_hover};
            """)

        submenu_scheme = []
        if color_submenu_text := values.get("color_submenu_text"):
            submenu_scheme.append(f"""
            --app-submenu-text-color: {color_submenu_text};
            """)

        color_scheme.append(f"""
        :root {{
        """)
        color_scheme.extend(navbar_scheme)
        color_scheme.extend(link_scheme)
        color_scheme.extend(button_scheme)
        color_scheme.extend(submenu_scheme)
        color_scheme.append(f"""
        }}
        """)
        if navbar_scheme:
            color_scheme.append(f"""
            .o_main_navbar {{
            """)
            if color_navbar_bg:
                color_scheme.append(f"""
                background-color: var(--NavBar-entry-backgroundColor);
                """)
            if color_navbar_border_bottom:
                color_scheme.append(f"""
                border-bottom: var(--app-navbar-border-bottom-color);
                """)
            if color_navbar_text:
                color_scheme.append(f"""
                color: var(--NavBar-entry-color);
                """)
            if color_navbar_bg_hover:
                color_scheme.append(f"""
                .show {{
                    .dropdown-toggle {{
                        background-color: var(--NavBar-entry-backgroundColor--hover);
                    }}
                }}
                """)

            color_scheme.append(f"""
            }}

            .o_main_navbar {{
                .o_nav_entry,
                .o_menu_systray .dropdown-toggle,
                .o_menu_brand,
                .o_grid_apps_menu__button,
                .o_navbar_breadcrumbs,
                .o_navbar_breadcrumbs .btn {{
            """)
            if color_navbar_bg:
                color_scheme.append(f"""
                    background-color: var(--NavBar-entry-backgroundColor);
                """)
            if color_navbar_text:
                color_scheme.append(f"""
                    color: var(--NavBar-entry-color);
                """)
            if color_navbar_border_bottom:
                color_scheme.append(f"""
                    border-bottom: var(--app-navbar-border-bottom-color);
                """)
            if color_navbar_bg_hover:
                color_scheme.append(f"""
                    &:hover, &:focus, &:active, &:focus:active {{
                        color: var(--NavBar-entry-color--hover);
                    }}
                }}
            }}

            $glowing-filter: drop-shadow(0 0 2px rgba(255, 255, 255, 0.8)) drop-shadow(0 0 8px var(--NavBar-entry-backgroundColor--hover)) !important;

            .o_main_navbar {{
                .o_menu_systray .dropdown-toggle {{
                    &:hover, &:focus, &:active, &:focus:active {{
                        &::after, i, img, span {{
                            filter: $glowing-filter;
                        }}
                    }}
                }}
                .o_navbar_breadcrumbs {{
                    &:hover, &:focus, &:active, &:focus:active {{
                        i, span {{
                            filter: $glowing-filter;
                        }}
                    }}
                }}
                .o_mobile_menu_toggle {{
                    &:hover, &:focus, &:active, &:focus:active {{
                        i, img {{
                            filter: $glowing-filter;
                        }}
                    }}
                }}
                .o_menu_brand {{
                    &:hover, &:focus, &:active, &:focus:active {{
                        filter: $glowing-filter;
                    }}
                }}
                .o_grid_apps_menu__button {{
                    &:hover, &:focus, &:active, &:focus:active {{
                        i {{
                            filter: $glowing-filter;
                        }}
                    }}
            """)

            color_scheme.append(f"""
                }}
            }}
            """)

        if link_scheme:
            color_scheme.append(f"""
            a,
            .btn-link {{
            """)
            if color_link_text:
                color_scheme.append(f"""
                color: var(--app-link-text-color);
                """)
            if color_link_text_hover:
                color_scheme.append(f"""
                &:hover {{
                    color: var(--app-link-text-color-hover);
                }}
                """)

            color_scheme.append(f"""
            }}

            .o_form_view {{
                .o_horizontal_separator,
                .oe_stat_button .o_button_icon,
                .oe_stat_button .o_stat_value,
                .o_form_statusbar .o_statusbar_status .o_arrow_button.o_arrow_button_current {{
            """)
            if color_link_text:
                color_scheme.append(f"""
                    color: var(--app-link-text-color);
                """)

            color_scheme.append(f"""
                }}
            }}
            """)

        if button_scheme:
            color_scheme.append(f"""
            .btn-primary:not(.disabled),
            .o-autocomplete--dropdown-menu .ui-menu-item > a.ui-state-active {{
            """)
            if color_button_text:
                color_scheme.append(f"""
                color: var(--app-button-text-color);
                """)
            if color_button_bg:
                color_scheme.append(f"""
                background-color: var(--app-button-bg-color);
                border-color: var(--app-button-bg-color);
                """)
            if color_button_bg_hover:
                color_scheme.append(f"""
                &:hover {{
                    background-color: var(--app-button-bg-color-hover);
                    border-color: var(--app-button-bg-color-hover);
                }}
                """)

            color_scheme.append(f"""
            }}

            .o_searchview .o_searchview_facet .o_searchview_facet_label {{
            """)
            if color_button_text:
                color_scheme.append(f"""
                color: var(--app-button-text-color);
                """)
            if color_button_bg:
                color_scheme.append(f"""
                background-color: var(--app-button-bg-color);
             }}

            .o_required_modifier {{
                &:focus-within,
                input:hover, .o_field_many2one_selection:hover {{
                    --o-input-border-color: var(--app-button-bg-color);
                    --o-caret-color: var(--app-button-bg-color);
                }}
            }}
            """)

        if submenu_scheme:
            color_scheme.append(f"""
            .dropdown-item {{
            """)
            if color_submenu_text:
                color_scheme.append(f"""
                color: var(--app-submenu-text-color);
            }}
            """)
        return "\n".join(color_scheme) or "// No Web Company Color SCSS Content\n"

    company_colors = fields.Serialized()
    color_navbar_bg = fields.Char("Navbar Background Color", sparse="company_colors")
    color_navbar_bg_hover = fields.Char(
        "Navbar Background Color Hover", sparse="company_colors"
    )
    color_navbar_border_bottom = fields.Char(
        "Navbar Bottom Border Color", sparse="company_colors"
    )
    color_navbar_text = fields.Char("Navbar Text Color", sparse="company_colors")
    color_button_text = fields.Char("Button Text Color", sparse="company_colors")
    color_button_bg = fields.Char("Button Background Color", sparse="company_colors")
    color_button_bg_hover = fields.Char(
        "Button Background Color Hover", sparse="company_colors"
    )
    color_link_text = fields.Char("Link Text Color", sparse="company_colors")
    color_link_text_hover = fields.Char(
        "Link Text Color Hover", sparse="company_colors"
    )
    color_submenu_text = fields.Char("Submenu Text Color", sparse="company_colors")
    scss_modif_timestamp = fields.Char("SCSS Modif. Timestamp")

    @api.model_create_multi
    def create(self, vals_list):
        records = super().create(vals_list)
        records.scss_create_or_update_attachment()
        return records

    def unlink(self):
        IrAttachmentObj = self.env["ir.attachment"]
        for record in self:
            IrAttachmentObj.sudo().search(
                [("url", "=", record.scss_get_url()), ("company_id", "=", record.id)]
            ).sudo().unlink()
        return super().unlink()

    def write(self, values):
        result = super().write(values)
        if not self.env.context.get("ignore_company_color"):
            fields_to_check = ["company_colors"] + [
                field_name
                for field_name, field in self._fields.items()
                if field.sparse == "company_colors"
            ]
            if any(field in values for field in fields_to_check):
                self.scss_create_or_update_attachment()
        return result

    def button_reset_colors(self):
        self.write({"company_colors": {}})
        # Reload like a regular save does, so the reset colors are applied
        return {"type": "ir.actions.client", "tag": "reload_context"}

    def button_compute_color(self):
        self.ensure_one()
        values = self.default_get(
            ["color_navbar_bg", "color_navbar_bg_hover", "color_navbar_text"]
        )
        if self.logo:
            _r, _g, _b = image_to_rgb(convert_to_image(self.logo))
            # Make color 10% darker
            _h, _l, _s = rgb_to_hls(_r, _g, _b)
            _l = max(0, _l - 0.1)
            _rd, _gd, _bd = hls_to_rgb(_h, _l, _s)
            # Calc. optimal text color (b/w)
            # Grayscale human vision perception (Rec. 709 values)
            _a = 1 - (0.2126 * _r + 0.7152 * _g + 0.0722 * _b)
            values.update(
                {
                    "color_navbar_bg": n_rgb_to_hex(_r, _g, _b),
                    "color_navbar_bg_hover": n_rgb_to_hex(_rd, _gd, _bd),
                    "color_navbar_border_bottom": n_rgb_to_hex(_rd, _gd, _bd),
                    "color_navbar_text": "#000" if _a < 0.5 else "#fff",
                }
            )
        self.update(values)

    @api.model
    def _get_web_company_color_active_company(self):
        try:
            active_company_id = int(
                request.httprequest.cookies.get("cids", "").split("-")[0]
            )
        except Exception:
            active_company_id = False
        return (
            self.env.user.company_ids.filtered(lambda c: c.id == active_company_id)
            or self.env.company
        )

    def _get_theme_color(self):
        self.ensure_one()
        if not self.color_navbar_bg:
            return False
        return self._compile_theme_color(self.color_navbar_bg)

    @api.model
    @tools.ormcache("color")
    def _compile_theme_color(self, color):
        scss_asset = ScssStylesheetAsset(
            "web_company_color.company_color_assets", url=URL_BASE
        )
        try:
            css = scss_asset.compile(f".o_theme_color {{ color: {color}; }}")
        except CompileError:
            return False
        match = re.search(r"color:\s*([^;]+);", css)
        return match and match.group(1).strip()

    def _scss_get_sanitized_values(self):
        self.ensure_one()
        # Clone company_color as dictionary to avoid ORM operations
        # This allow extend company_colors and only sanitize selected fields
        # or add custom values
        values = dict(self.company_colors or {})
        # The SCSS is compiled alone, so Odoo SCSS variables
        # (like $o-brand-odoo) are not available: use literal colors.
        values.update(
            {
                "color_navbar_bg": values.get("color_navbar_bg") or False,
                "color_navbar_bg_hover": values.get("color_navbar_bg_hover")
                or False,
                "color_navbar_border_bottom": values.get("color_navbar_border_bottom")
                or False,
                "color_navbar_text": values.get("color_navbar_text") or False,
                "color_button_bg": values.get("color_button_bg") or False,
                "color_button_bg_hover": values.get("color_button_bg_hover")
                or False,
                "color_button_text": values.get("color_button_text") or False,
                "color_link_text": values.get("color_link_text") or False,
                "color_link_text_hover": values.get("color_link_text_hover")
                or False,
                "color_submenu_text": values.get("color_submenu_text") or False,
            }
        )
        return values

    def _scss_generate_content(self):
        self.ensure_one()
        # ir.attachment need files with content to work
        if not self.company_colors:
            return "// No Web Company Color SCSS Content\n"
        return self._get_scss_template(self._scss_get_sanitized_values())

    def scss_get_url(self):
        self.ensure_one()
        return URL_SCSS_GEN_TEMPLATE % self.id

    def scss_create_or_update_attachment(self):
        IrAttachmentObj = self.env["ir.attachment"]
        for record in self:
            custom_url = record.scss_get_url()
            SCSS_asset = ScssStylesheetAsset(
                "web_company_color.company_color_assets", url=custom_url
            )
            compiled_CSS = SCSS_asset.compile(record._scss_generate_content())
            datas = base64.b64encode(compiled_CSS.encode("utf-8"))
            custom_attachment = IrAttachmentObj.sudo().search(
                [("url", "=", custom_url), ("company_id", "=", record.id)]
            )
            values = {
                "datas": datas,
                "url": custom_url,
                "name": custom_url,
                "company_id": record.id,
                "type": "binary",
                "mimetype": "text/css",
            }
            if custom_attachment:
                custom_attachment.sudo().write(values)
            else:
                IrAttachmentObj.sudo().create(values)
        self.env.registry.clear_cache()
