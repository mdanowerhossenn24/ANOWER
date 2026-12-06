import base64
import json
import urllib.request
import flet as ft

SUPABASE_URL = "আপনার_SUPABASE_URL_এখানে_দিন"
SUPABASE_KEY = "আপনার_SUPABASE_ANON_KEY_এখানে_দিন"


def supabase_request(method, endpoint, data=None):
    url = f"{SUPABASE_URL}/rest/v1/{endpoint}"
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
        "Prefer": "return=minimal",
    }
    body = json.dumps(data).encode("utf-8") if data else None
    req = urllib.request.Request(url, data=body, headers=headers, method=method)
    with urllib.request.urlopen(req) as res:
        if method == "GET":
            return json.loads(res.read().decode("utf-8"))
        return True


def main(page: ft.Page):
    page.title = "ANOWER"
    page.scroll = "adaptive"
    page.padding = 20

    file_picker = ft.FilePicker()
    selected_image_b64 = None

    header = ft.Container(
        content=ft.Column(
            [
                ft.Text("ANOWER", size=24, weight="bold", color="white"),
                ft.Text("Owner: Anower | গল্প ও ছবি শেয়ার করার প্ল্যাটফর্ম", size=12, color="#E3F2FD"),
            ],
            spacing=2,
        ),
        bgcolor="#1565C0",
        padding=15,
        border_radius=8,
        width=float("inf"),
    )

    author_input = ft.TextField(label="লেখকের নাম", border_radius=8)
    title_input = ft.TextField(label="গল্পের নাম", border_radius=8)
    story_input = ft.TextField(
        label="আপনার গল্প লিখুন...",
        multiline=True,
        min_lines=5,
        max_lines=10,
        border_radius=8,
    )

    image_status = ft.Text("কোনো ছবি সিলেক্ট করা হয়নি", color="grey")
    posts_column = ft.Column(spacing=15)

    def load_stories():
        posts_column.controls.clear()
        try:
            stories = supabase_request("GET", "stories?select=*&order=id.desc")
            for item in stories:
                card_items = [
                    ft.Text(item.get("title", ""), size=18, weight="bold"),
                    ft.Text(f"লেখক: {item.get('author', 'Anower')}", size=12, color="grey"),
                    ft.Text(item.get("content", ""), size=14),
                ]
                if item.get("image_base64"):
                    card_items.insert(
                        0,
                        ft.Image(
                            src_base64=item["image_base64"],
                            height=200,
                            fit=ft.ImageFit.COVER,
                            border_radius=8,
                        ),
                    )
                posts_column.controls.append(
                    ft.Container(
                        content=ft.Column(card_items, spacing=6),
                        padding=15,
                        border=ft.border.all(1, "#E0E0E0"),
                        border_radius=10,
                    )
                )
        except Exception as ex:
            posts_column.controls.append(ft.Text(f"লোড হতে সমস্যা: {ex}", color="red"))
        page.update()

    async def pick_image(e):
        nonlocal selected_image_b64
        files = await file_picker.pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.IMAGE,
        )
        if files and files[0].path:
            with open(files[0].path, "rb") as f:
                selected_image_b64 = base64.b64encode(f.read()).decode("utf-8")
            image_status.value = f"সিলেক্ট করা হয়েছে: {files[0].name}"
            image_status.color = "green"
        else:
            selected_image_b64 = None
            image_status.value = "কোনো ছবি সিলেক্ট করা হয়নি"
            image_status.color = "grey"
        page.update()

    def save_post(e):
        nonlocal selected_image_b64
        if not title_input.value or not story_input.value:
            return

        new_story = {
            "author": author_input.value or "Anower",
            "title": title_input.value,
            "content": story_input.value,
            "image_base64": selected_image_b64 or "",
        }

        try:
            supabase_request("POST", "stories", new_story)
            title_input.value = ""
            story_input.value = ""
            selected_image_b64 = None
            image_status.value = "কোনো ছবি সিলেক্ট করা হয়নি"
            image_status.color = "grey"
            load_stories()
        except Exception as ex:
            image_status.value = f"সেভ ব্যর্থ: {ex}"
            image_status.color = "red"
            page.update()

    page.add(
        header,
        author_input,
        title_input,
        story_input,
        ft.Row(
            [
                ft.ElevatedButton("ছবি সিলেক্ট করুন", icon=ft.Icons.IMAGE, on_click=pick_image),
                image_status,
            ],
            wrap=True,
        ),
        ft.ElevatedButton("পোস্ট সেভ করুন", on_click=save_post, width=float("inf")),
        ft.Divider(),
        ft.Row(
            [
                ft.Text("গল্পসমূহ:", size=18, weight="bold"),
                ft.IconButton(icon=ft.Icons.REFRESH, on_click=lambda e: load_stories()),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
        posts_column,
    )

    load_stories()


ft.run(main)
