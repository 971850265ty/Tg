import customtkinter as ctk
from tkinter import ttk
import json
import os
from datetime import datetime

# Thiết lập giao diện tối/sáng
ctk.set_appearance_mode("System")  
ctk.set_default_color_theme("blue")  

class HeadlockMenuTable(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Cấu hình cửa sổ
        self.title("HEADLOCK MENU - BẢng QUẢN LÝ PROFIL")
        self.geometry("900x700")
        self.resizable(True, True)

        # Config file
        self.CONFIG_FILE = "headlock_profiles.json"
        self.load_profiles()

        # Tạo frame chính chia thành 2 phần
        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=10, pady=10)

        # ========== PHẦN TRÁI: SIDEBAR ==========
        self.sidebar_frame = ctk.CTkFrame(self.main_frame, width=250, fg_color="gray20")
        self.sidebar_frame.pack(side="left", fill="y", padx=(0, 10))

        # Tiêu đề Sidebar
        self.sidebar_title = ctk.CTkLabel(
            self.sidebar_frame, 
            text="HỆ THỐNG HEADLOCK", 
            font=ctk.CTkFont(size=16, weight="bold")
        )
        self.sidebar_title.pack(padx=15, pady=15)

        # Danh sách profil
        self.profile_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="PROFIL CÓ SẴN:",
            font=ctk.CTkFont(size=12, weight="bold")
        )
        self.profile_label.pack(padx=15, pady=(10, 5), anchor="w")

        # Scrollable frame cho profil
        self.profile_scroll_frame = ctk.CTkScrollableFrame(self.sidebar_frame, fg_color="transparent")
        self.profile_scroll_frame.pack(fill="both", expand=True, padx=10, pady=5)

        self.profile_buttons = {}
        self.create_profile_buttons()

        # Nút tạo profil mới
        self.new_profile_btn = ctk.CTkButton(
            self.sidebar_frame,
            text="➕ Tạo Profil Mới",
            command=self.create_new_profile,
            fg_color="green",
            hover_color="darkgreen",
            height=35
        )
        self.new_profile_btn.pack(padx=10, pady=10, fill="x")

        # ========== PHẦN PHẢI: BẢNG VÀ CHI TIẾT ==========
        self.right_frame = ctk.CTkFrame(self.main_frame)
        self.right_frame.pack(side="right", fill="both", expand=True)

        # Tiêu đề phía trên
        self.table_title = ctk.CTkLabel(
            self.right_frame,
            text="BẢNG QUẢN LÝ PROFIL",
            font=ctk.CTkFont(size=18, weight="bold")
        )
        self.table_title.pack(padx=20, pady=15)

        # Tạo Treeview (bảng)
        self.create_table()

        # Frame cho các điều khiển
        self.control_frame = ctk.CTkFrame(self.right_frame)
        self.control_frame.pack(fill="x", padx=20, pady=10)

        # Nút xóa profil
        self.delete_btn = ctk.CTkButton(
            self.control_frame,
            text="🗑️ Xóa Profil",
            command=self.delete_profile,
            fg_color="red",
            hover_color="darkred",
            width=120
        )
        self.delete_btn.pack(side="left", padx=5)

        # Nút lưu cấu hình
        self.save_btn = ctk.CTkButton(
            self.control_frame,
            text="💾 Lưu",
            command=self.save_profiles,
            fg_color="blue",
            hover_color="darkblue",
            width=120
        )
        self.save_btn.pack(side="left", padx=5)

        # Nút tải lại
        self.reload_btn = ctk.CTkButton(
            self.control_frame,
            text="🔄 Tải Lại",
            command=self.reload_profiles,
            fg_color="orange",
            hover_color="darkorange",
            width=120
        )
        self.reload_btn.pack(side="left", padx=5)

        # ========== PHẦN CHI TIẾT PROFIL ==========
        self.detail_frame = ctk.CTkFrame(self.right_frame, fg_color="gray20")
        self.detail_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        self.create_detail_panel()

        # Chọn profil đầu tiên mặc định
        if self.profiles:
            first_profile = list(self.profiles.keys())[0]
            self.select_profile(first_profile)

    def create_table(self):
        """Tạo bảng Treeview hiển thị danh sách profil"""
        # Frame cho bảng
        table_frame = ctk.CTkFrame(self.right_frame)
        table_frame.pack(fill="both", expand=True, padx=20, pady=10)

        # Định nghĩa cột
        columns = ("Tên Profil", "Độ Nhạy", "Trạng Thái", "Cập Nhật Lúc")
        
        # Tạo Treeview
        self.tree = ttk.Treeview(table_frame, columns=columns, height=8, show="headings")
        
        # Định dạng cột
        self.tree.column("Tên Profil", width=200, anchor="w")
        self.tree.column("Độ Nhạy", width=100, anchor="center")
        self.tree.column("Trạng Thái", width=120, anchor="center")
        self.tree.column("Cập Nhật Lúc", width=200, anchor="center")

        # Tiêu đề cột
        for col in columns:
            self.tree.heading(col, text=col)

        # Scrollbar
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        # Pack
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind sự kiện click
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # Tải dữ liệu vào bảng
        self.refresh_table()

    def refresh_table(self):
        """Làm mới bảng với dữ liệu từ profiles"""
        # Xóa tất cả items cũ
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Thêm dữ liệu mới
        for name, data in self.profiles.items():
            sensitivity = data.get("sensitivity", 50)
            status = "✅ Bật" if data.get("enabled", False) else "❌ Tắt"
            updated = data.get("updated_at", "Chưa cập nhật")
            
            self.tree.insert("", "end", values=(name, f"{sensitivity}%", status, updated))

    def create_profile_buttons(self):
        """Tạo nút cho mỗi profil"""
        self.profile_buttons.clear()
        for name in self.profiles.keys():
            btn = ctk.CTkButton(
                self.profile_scroll_frame,
                text=name,
                command=lambda n=name: self.select_profile(n),
                fg_color="gray30",
                hover_color="gray40",
                height=40,
                font=ctk.CTkFont(size=12)
            )
            btn.pack(fill="x", padx=5, pady=5)
            self.profile_buttons[name] = btn

    def select_profile(self, profile_name):
        """Chọn một profil"""
        self.selected_profile = profile_name
        
        # Cập nhật màu nút
        for name, btn in self.profile_buttons.items():
            if name == profile_name:
                btn.configure(fg_color="blue")
            else:
                btn.configure(fg_color="gray30")

        # Cập nhật chi tiết
        self.update_detail_panel(profile_name)

        # Chọn row trong bảng
        for item in self.tree.get_children():
            if self.tree.item(item, "values")[0] == profile_name:
                self.tree.selection_set(item)
                self.tree.see(item)
                break

    def create_detail_panel(self):
        """Tạo panel chi tiết profil"""
        # Tiêu đề
        self.detail_title = ctk.CTkLabel(
            self.detail_frame,
            text="CHI TIẾT PROFIL",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white"
        )
        self.detail_title.pack(padx=15, pady=10, anchor="w")

        # Scroll frame cho chi tiết
        self.detail_scroll = ctk.CTkScrollableFrame(self.detail_frame, fg_color="transparent")
        self.detail_scroll.pack(fill="both", expand=True, padx=15, pady=10)

        # Tên profil
        ctk.CTkLabel(self.detail_scroll, text="Tên Profil:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 5))
        self.detail_name_var = ctk.StringVar()
        self.detail_name_entry = ctk.CTkEntry(self.detail_scroll, textvariable=self.detail_name_var)
        self.detail_name_entry.pack(fill="x", padx=10, pady=(0, 10))

        # Độ nhạy
        ctk.CTkLabel(self.detail_scroll, text="Độ Nhạy (0-100%):", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 5))
        self.detail_sensitivity_var = ctk.DoubleVar()
        self.detail_sensitivity_slider = ctk.CTkSlider(
            self.detail_scroll,
            from_=0,
            to=100,
            variable=self.detail_sensitivity_var,
            command=self.on_sensitivity_change
        )
        self.detail_sensitivity_slider.pack(fill="x", padx=10, pady=(0, 5))
        self.detail_sensitivity_label = ctk.CTkLabel(self.detail_scroll, text="50%")
        self.detail_sensitivity_label.pack(anchor="w", padx=10, pady=(0, 10))

        # Trạng thái
        ctk.CTkLabel(self.detail_scroll, text="Trạng Thái:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 5))
        self.detail_status_var = ctk.StringVar(value="off")
        self.detail_status_switch = ctk.CTkSwitch(
            self.detail_scroll,
            text="Kích hoạt",
            variable=self.detail_status_var,
            onvalue="on",
            offvalue="off"
        )
        self.detail_status_switch.pack(anchor="w", padx=10, pady=(0, 10))

        # Loại thiết bị
        ctk.CTkLabel(self.detail_scroll, text="Loại Thiết Bị:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 5))
        self.detail_type_var = ctk.StringVar(value="Mouse")
        self.detail_type_menu = ctk.CTkOptionMenu(
            self.detail_scroll,
            values=["Mouse", "Joystick", "Trackpad", "Keyboard"],
            variable=self.detail_type_var
        )
        self.detail_type_menu.pack(fill="x", padx=10, pady=(0, 10))

        # Ghi chú
        ctk.CTkLabel(self.detail_scroll, text="Ghi Chú:", font=ctk.CTkFont(size=12, weight="bold")).pack(anchor="w", pady=(10, 5))
        self.detail_note_text = ctk.CTkTextbox(self.detail_scroll, height=80)
        self.detail_note_text.pack(fill="x", padx=10, pady=(0, 10))

        # Nút cập nhật
        self.detail_update_btn = ctk.CTkButton(
            self.detail_scroll,
            text="✅ Cập Nhật Chi Tiết",
            command=self.update_profile_detail,
            fg_color="green",
            hover_color="darkgreen",
            height=35
        )
        self.detail_update_btn.pack(fill="x", padx=10, pady=10)

    def update_detail_panel(self, profile_name):
        """Cập nhật panel chi tiết với dữ liệu profil"""
        profile = self.profiles.get(profile_name, {})

        self.detail_name_var.set(profile_name)
        sensitivity = profile.get("sensitivity", 50)
        self.detail_sensitivity_var.set(sensitivity)
        self.detail_sensitivity_label.configure(text=f"{int(sensitivity)}%")
        
        status = "on" if profile.get("enabled", False) else "off"
        self.detail_status_var.set(status)

        device_type = profile.get("type", "Mouse")
        self.detail_type_var.set(device_type)

        note = profile.get("note", "")
        self.detail_note_text.delete("1.0", "end")
        self.detail_note_text.insert("1.0", note)

    def on_sensitivity_change(self, value):
        """Cập nhật nhãn độ nhạy"""
        self.detail_sensitivity_label.configure(text=f"{int(value)}%")

    def update_profile_detail(self):
        """Lưu chi tiết profil vào bộ nhớ"""
        if not hasattr(self, 'selected_profile'):
            return

        old_name = self.selected_profile
        new_name = self.detail_name_var.get().strip()

        if not new_name:
            self.show_message("Lỗi", "Tên profil không được trống!")
            return

        # Nếu tên đã thay đổi, xóa profil cũ và thêm cái mới
        if new_name != old_name:
            if new_name in self.profiles:
                self.show_message("Lỗi", "Tên profil đã tồn tại!")
                return
            
            old_data = self.profiles.pop(old_name)
            self.profiles[new_name] = old_data
            self.selected_profile = new_name

        # Cập nhật dữ liệu
        profile = self.profiles[self.selected_profile]
        profile["sensitivity"] = int(self.detail_sensitivity_var.get())
        profile["enabled"] = self.detail_status_var.get() == "on"
        profile["type"] = self.detail_type_var.get()
        profile["note"] = self.detail_note_text.get("1.0", "end-1c")
        profile["updated_at"] = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

        # Cập nhật UI
        self.create_profile_buttons()
        self.refresh_table()
        self.select_profile(self.selected_profile)
        self.show_message("Thành Công", "Profil đã được cập nhật!")

    def create_new_profile(self):
        """Tạo profil mới"""
        # Tìm tên profil mới
        i = 1
        while f"Profil {i}" in self.profiles:
            i += 1
        
        new_name = f"Profil {i}"
        
        # Thêm profil mới
        self.profiles[new_name] = {
            "sensitivity": 50,
            "enabled": False,
            "type": "Mouse",
            "note": "",
            "updated_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        }

        # Cập nhật UI
        self.create_profile_buttons()
        self.refresh_table()
        self.select_profile(new_name)
        self.show_message("Thành Công", f"Profil mới '{new_name}' đã được tạo!")

    def delete_profile(self):
        """Xóa profil được chọn"""
        if not hasattr(self, 'selected_profile'):
            self.show_message("Lỗi", "Chọn profil để xóa!")
            return

        if len(self.profiles) == 1:
            self.show_message("Lỗi", "Không thể xóa profil cuối cùng!")
            return

        profile_name = self.selected_profile
        self.profiles.pop(profile_name, None)

        # Chọn profil đầu tiên khác
        if self.profiles:
            new_selected = list(self.profiles.keys())[0]
            self.create_profile_buttons()
            self.refresh_table()
            self.select_profile(new_selected)

        self.show_message("Thành Công", f"Profil '{profile_name}' đã được xóa!")

    def on_tree_select(self, event):
        """Sự kiện khi chọn item trong bảng"""
        selected = self.tree.selection()
        if selected:
            item = selected[0]
            profile_name = self.tree.item(item, "values")[0]
            self.select_profile(profile_name)

    def load_profiles(self):
        """Tải profil từ file JSON"""
        if os.path.exists(self.CONFIG_FILE):
            try:
                with open(self.CONFIG_FILE, 'r', encoding='utf-8') as f:
                    self.profiles = json.load(f)
            except:
                self.profiles = self.get_default_profiles()
        else:
            self.profiles = self.get_default_profiles()

    def get_default_profiles(self):
        """Profil mặc định"""
        return {
            "Gaming": {
                "sensitivity": 75,
                "enabled": True,
                "type": "Mouse",
                "note": "Cài đặt cho game FPS",
                "updated_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            },
            "Desktop": {
                "sensitivity": 50,
                "enabled": False,
                "type": "Mouse",
                "note": "Cài đặt cho máy tính để bàn",
                "updated_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            },
            "Laptop": {
                "sensitivity": 40,
                "enabled": False,
                "type": "Trackpad",
                "note": "Cài đặt cho laptop",
                "updated_at": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
            }
        }

    def save_profiles(self):
        """Lưu profil vào file JSON"""
        try:
            with open(self.CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(self.profiles, f, ensure_ascii=False, indent=4)
            self.show_message("Thành Công", "Cấu hình đã được lưu!")
        except Exception as e:
            self.show_message("Lỗi", f"Lỗi khi lưu: {str(e)}")

    def reload_profiles(self):
        """Tải lại profil từ file"""
        self.load_profiles()
        self.create_profile_buttons()
        self.refresh_table()
        if self.profiles:
            self.select_profile(list(self.profiles.keys())[0])
        self.show_message("Thành Công", "Profil đã được tải lại!")

    def show_message(self, title, message):
        """Hiển thị thông báo"""
        # Tạo cửa sổ thông báo tạm thời
        msg_window = ctk.CTkToplevel(self)
        msg_window.title(title)
        msg_window.geometry("300x120")
        msg_window.resizable(False, False)

        label = ctk.CTkLabel(msg_window, text=message, wraplength=280)
        label.pack(padx=20, pady=20)

        btn = ctk.CTkButton(msg_window, text="OK", command=msg_window.destroy)
        btn.pack(pady=10)

        msg_window.grab_set()


# Chạy chương trình
if __name__ == "__main__":
    app = HeadlockMenuTable()
    app.mainloop()
