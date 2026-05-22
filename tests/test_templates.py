from jinja2 import Environment, FileSystemLoader, select_autoescape


def test_user_and_admin_templates_load() -> None:
    env = Environment(
        loader=FileSystemLoader("app/templates"),
        autoescape=select_autoescape(),
    )

    template_names = [
        "user/base.html",
        "user/home.html",
        "user/articles/list.html",
        "user/articles/detail.html",
        "admin/base.html",
        "admin/login.html",
        "admin/dashboard.html",
        "admin/articles/list.html",
        "admin/articles/form.html",
        "admin/tags/list.html",
        "admin/tags/form.html",
    ]

    for template_name in template_names:
        assert env.get_template(template_name) is not None


def test_footer_text_is_available_in_shared_template_context() -> None:
    from app.adapters.http.templates import common_template_context

    assert "footer_text" in common_template_context(None)
