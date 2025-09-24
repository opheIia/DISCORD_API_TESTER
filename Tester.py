import os
import json
import httpx
import tkinter as tk
import customtkinter as ctk
from tkinter import filedialog, messagebox
from dotenv import load_dotenv
load_dotenv()
default_token = os.getenv("DISCORD_TOKEN", "")
token_profiles_file = "token_profiles.json"
discord_API = "https://discord.com/api/v10"

def load_profiles():
    if os.path.exists(token_profiles_file):
        try:
            with open(token_profiles_file, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            return {}
    return {}

def save_profiles(profiles):
    with open(token_profiles_file, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=2)

class DiscordTesterApp:
    def __init__(self, app):
        self.app = app
        self.app.title("Discord API Tester")
        self.app.geometry("950x640")
        self.app.resizable(False, False)
        self.app.configure(bg="#1e1e2f")
        self.container = ctk.CTkFrame(self.app, corner_radius=18, fg_color="#2b2b3c")
        self.container.pack(expand=True, fill="both", padx=15, pady=15)
        self.container.grid_columnconfigure(1, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        self.sidebar = ctk.CTkFrame(self.container, width=260, corner_radius=15, fg_color="#242434")
        self.sidebar.grid(row=0, column=0, sticky="nswe", padx=(12, 6), pady=12)
        self.sidebar.grid_rowconfigure(14, weight=1)

        ctk.CTkLabel(self.sidebar, text="T O K E N", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(12, 6))

        self.token_entry = ctk.CTkEntry(self.sidebar, width=220, placeholder_text="Enter Token")
        self.token_entry.insert(0, default_token)
        self.token_entry.pack(pady=(0, 8))
        self.token_profiles = load_profiles()
        profile_names = list(self.token_profiles.keys()) or ["<no profiles>"]
        self.profile_var = ctk.StringVar(value=profile_names[0])
        self.profile_dropdown = ctk.CTkOptionMenu(
            self.sidebar,
            values=profile_names,
            variable=self.profile_var,
            command=self.on_profile_select,
            width=220,
        )
        self.profile_dropdown.pack(pady=(0, 6))

        ctk.CTkButton(self.sidebar, text="Save User", width=220, command=self.save_current_profile).pack(pady=(4, 2))
        ctk.CTkButton(self.sidebar, text="Delete User", width=220, command=self.delete_current_profile).pack(pady=(0, 12))
        ctk.CTkLabel(self.sidebar, text="S H O R T C U T S", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=(6, 6))
       
        self.quick_actions = {
            "Profile Info": self.get_me,
            "List Guilds": self.list_guilds,
            "List Channels (Guild)": self.list_channels,
            "List Friends": self.list_friends,
            "Send Message": self.send_message,
            "Change Status": self.set_custom_status,
            "Change Theme": self.change_theme,
            "Get Connections": self.get_connections,
            "Get Nitro Status": self.get_user_nitro,
            "Get Websockets": self.get_gateway
        }
        self.quick_action_var = ctk.StringVar(value="Select an action")

        def run_quick_action(choice):
            if choice in self.quick_actions:
                self.quick_actions[choice]()
        self.quick_action_dropdown = ctk.CTkOptionMenu(
            self.sidebar,
            values=list(self.quick_actions.keys()),
            variable=self.quick_action_var,
            command=run_quick_action,
            fg_color="#3a3a4d",
            button_color="#4a4a5c",
            button_hover_color="#5a5a6c",
            dropdown_fg_color="#2e2e40",
            dropdown_hover_color="#44445a",
            corner_radius=10,
            width=220,
            anchor="w",
        )
        self.quick_action_dropdown.pack(pady=6, padx=8)
        self.main = ctk.CTkFrame(self.container, corner_radius=15, fg_color="#1e1e2f")
        self.main.grid(row=0, column=1, sticky="nswe", padx=(6, 12), pady=12)
        self.main.grid_columnconfigure(0, weight=1)
        self.method_var = ctk.StringVar(value="GET")
        self.method_dropdown = ctk.CTkOptionMenu(
            self.main,
            values=["GET", "POST", "PUT", "PATCH", "DELETE"],
            variable=self.method_var,
            width=100,
        )
        self.method_dropdown.grid(row=0, column=0, padx=6, pady=10, sticky="w")
        self.endpoint_entry = ctk.CTkEntry(self.main, placeholder_text="/users/@me")
        self.endpoint_entry.grid(row=1, column=0, padx=6, pady=(0, 10), sticky="we")
        ctk.CTkLabel(self.main, text="Request Body (JSON)").grid(row=2, column=0, sticky="w", padx=6)
        self.body_text = ctk.CTkTextbox(self.main, height=140)
        self.body_text.insert("1.0", "{}")
        self.body_text.grid(row=3, column=0, padx=6, pady=6, sticky="we")
        self.send_button = ctk.CTkButton(self.main, text="Send Request", command=self.send_request)
        self.send_button.grid(row=4, column=0, sticky="w", padx=6, pady=8)
        ctk.CTkLabel(self.main, text="Response").grid(row=5, column=0, sticky="w", padx=6)
        self.response_box = ctk.CTkTextbox(self.main, height=260)
        self.response_box.grid(row=6, column=0, padx=6, pady=6, sticky="nswe")
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        self.watermark = ctk.CTkLabel(
            self.app,
            text="V",
            font=ctk.CTkFont(size=10, weight="normal"),
            text_color="#474641",
            fg_color=None
        )
        self.watermark.place(relx=0.005, rely=1.0, anchor="sw", y=-2)

    def on_profile_select(self, selection):
        if selection in self.token_profiles:
            self.token_entry.delete(0, "end")
            self.token_entry.insert(0, self.token_profiles[selection])

    def save_current_profile(self):
        name = ctk.CTkInputDialog(text="Profile name (unique):", title="Save User").get_input()
        if not name:
            return
        token = self.token_entry.get().strip()
        if not token:
            messagebox.showwarning("Save User", "Token is empty.")
            return
        self.token_profiles[name] = token
        save_profiles(self.token_profiles)
        self.profile_dropdown.configure(values=list(self.token_profiles.keys()))
        self.profile_var.set(name)
        messagebox.showinfo("Save User", f"Saved user '{name}'.")

    def delete_current_profile(self):
        name = self.profile_var.get()
        if name not in self.token_profiles:
            messagebox.showinfo("Delete User", "No user selected or none exist.")
            return
        if messagebox.askyesno("Delete User", f"Delete user '{name}'?"):
            del self.token_profiles[name]
            save_profiles(self.token_profiles)
            values = list(self.token_profiles.keys()) or ["<no profiles>"]
            self.profile_dropdown.configure(values=values)
            self.profile_var.set(values[0])
            messagebox.showinfo("Delete User", "Deleted.")

    def get_me(self):
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/users/@me")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")

    def list_guilds(self):
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/users/@me/guilds")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")

    def list_channels(self):
        gid = ctk.CTkInputDialog(text="Guild ID:", title="List Channels").get_input()
        if not gid:
            return
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, f"/guilds/{gid}/channels")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")

    def send_message(self):
        cid = ctk.CTkInputDialog(text="Channel ID:", title="Send Message").get_input()
        if not cid:
            return
        self.method_var.set("POST")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, f"/channels/{cid}/messages")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", '{"content": "Hello from tester!"}')

    def set_custom_status(self):
        txt = ctk.CTkInputDialog(text="Enter Status Text", title="Custom Status").get_input()
        if not txt:
            return
        body = {"custom_status": {"text": txt}}
        self.method_var.set("PATCH")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/users/@me/settings")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", json.dumps(body, indent=2))

    def list_friends(self):
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/users/@me/relationships")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")

    def change_theme(self):
        theme = ctk.CTkInputDialog(text="Enter Theme (dark/light)", title="Change Theme").get_input()
        if not theme:
            return
        self.method_var.set("PATCH")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/users/@me/settings")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", json.dumps({"theme": theme}, indent=2))
    
    def get_connections(self):
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/users/@me/connections")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")
    
    def get_user_nitro(self):
        uid = ctk.CTkInputDialog(text="User ID:", title="Get Nitro Status").get_input()
        if not uid:
            return
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, f"/users/{uid}/profile")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")

    def get_gateway(self):
        self.method_var.set("GET")
        self.endpoint_entry.delete(0, "end")
        self.endpoint_entry.insert(0, "/gateway/bot")
        self.body_text.delete("1.0", "end")
        self.body_text.insert("1.0", "{}")

    def get_headers(self):
        token = self.token_entry.get().strip()
        if not token:
            raise RuntimeError(" No token provided.")
        prefix = "Bot " if not token.startswith("mfa.") and len(token) == 59 else ""
        return {"Authorization": f"{prefix}{token}", "Content-Type": "application/json"}

    def send_request(self):
        method = self.method_var.get().upper()
        endpoint = self.endpoint_entry.get().strip()
        if not endpoint.startswith("/"):
            endpoint = "/" + endpoint
        body_raw = self.body_text.get("1.0", "end").strip()
        url = f"{discord_API}{endpoint}"
        data = None
        if body_raw and body_raw != "{}":
            try:
                data = json.loads(body_raw)
            except:
                self.show_response("❌ Invalid JSON body.", "red")
                return
        try:
            with httpx.Client() as client:
                resp = client.request(method, url, headers=self.get_headers(), json=data, timeout=30.0)
            status_code = resp.status_code
            status_line = f"Status: {status_code}\n"
            tag = "green" if 200 <= status_code < 300 else "red"
            try:
                pretty_body = json.dumps(resp.json(), indent=2, ensure_ascii=False)
            except:
                pretty_body = resp.text
            self.show_response(status_line, tag)
            self.append_response(pretty_body)
        except Exception as e:
            self.show_response(f" Error: {e}", "red")

    def show_response(self, text, tag=None):
        self.response_box.configure(state="normal")
        self.response_box.delete("1.0", "end")
        if tag:
            self.response_box.insert("1.0", text, (tag,))
            self.response_box.tag_config("green", foreground="lime")
            self.response_box.tag_config("red", foreground="red")
        else:
            self.response_box.insert("1.0", text)
        self.response_box.configure(state="disabled")

    def append_response(self, text):
        self.response_box.configure(state="normal")
        self.response_box.insert("end", text)
        self.response_box.configure(state="disabled")

if __name__ == "__main__":
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")
    root = ctk.CTk()
    DiscordTesterApp(root)
    root.mainloop()
