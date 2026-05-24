import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import json
from typing import Set, List, Dict, Any
class Luat:
    def __init__(self, dieu_kien: List[str], ket_luan: str):
        self.dieu_kien = dieu_kien
        self.ket_luan = ket_luan
        self.id = f"{'&'.join(sorted(dieu_kien))}->{ket_luan}"
    def __str__(self):
        return f"Nếu {' và '.join(self.dieu_kien)} thì {self.ket_luan}"
    def __eq__(self, other):
        return self.id == other.id
    def __hash__(self):
        return hash(self.id)
    def to_dict(self):
        return {"dieu_kien": self.dieu_kien, "ket_luan": self.ket_luan}
    @classmethod
    def from_dict(cls, data):
        return cls(data["dieu_kien"], data["ket_luan"])
class MaySuyDien:
    def __init__(self):
        self.cac_luat: Set[Luat] = set()
        self.cac_su_kien: Set[str] = set()
        self.cac_muc_tieu: Set[str] = set()
        self.nhat_ky_suy_dien: List[str] = []
        self.luat_da_su_dung: Set[str] = set()
    def them_luat(self, dieu_kien: List[str], ket_luan: str) -> bool:
        """Thêm luật mới, trả về True nếu thành công, False nếu luật đã tồn tại"""
        luat_moi = Luat(dieu_kien, ket_luan)
        if luat_moi in self.cac_luat:
            return False
        self.cac_luat.add(luat_moi)
        return True
    def xoa_luat(self, dieu_kien: List[str], ket_luan: str) -> bool:
        """Xóa luật, trả về True nếu thành công"""
        luat_can_xoa = Luat(dieu_kien, ket_luan)
        if luat_can_xoa in self.cac_luat:
            self.cac_luat.remove(luat_can_xoa)
            return True
        return False
    def them_su_kien(self, su_kien: str) -> bool:
        """Thêm sự kiện mới, trả về True nếu thành công"""
        if su_kien in self.cac_su_kien:
            return False
        self.cac_su_kien.add(su_kien)
        return True
    def xoa_su_kien(self, su_kien: str) -> bool:
        """Xóa sự kiện, trả về True nếu thành công"""
        if su_kien in self.cac_su_kien:
            self.cac_su_kien.remove(su_kien)
            return True
        return False
    def kiem_tra_luat_trung(self, dieu_kien: List[str], ket_luan: str) -> bool:
        """Kiểm tra xem luật đã tồn tại chưa"""
        luat_kiem_tra = Luat(dieu_kien, ket_luan)
        return luat_kiem_tra in self.cac_luat
    def ghi_nhan(self, thong_bao: str):
        self.nhat_ky_suy_dien.append(thong_bao)
    def xoa_nhat_ky(self):
        self.nhat_ky_suy_dien.clear()
        self.luat_da_su_dung.clear()
    def suy_dien_tien(self) -> Set[str]:
        """Suy diễn tiến với logic tránh lặp vô hạn"""
        self.xoa_nhat_ky()
        self.ghi_nhan("Đang thực hiện suy diễn tiến")
        
        su_kien_ban_dau = self.cac_su_kien.copy()
        su_kien_moi = True
        buoc = 1
        luat_da_ap_dung = set()
        while su_kien_moi:
            su_kien_moi = False
            luat_ap_dung_trong_buoc = []
            for luat in self.cac_luat:
                if (luat.id not in luat_da_ap_dung and 
                    all(dieu_kien in self.cac_su_kien for dieu_kien in luat.dieu_kien) and 
                    luat.ket_luan not in self.cac_su_kien):  
                    # Áp dụng luật
                    self.cac_su_kien.add(luat.ket_luan)
                    luat_da_ap_dung.add(luat.id)
                    luat_ap_dung_trong_buoc.append(luat)
                    su_kien_moi = True
            if luat_ap_dung_trong_buoc:
                self.ghi_nhan(f"\nBước {buoc}:")
                for luat in luat_ap_dung_trong_buoc:
                    self.ghi_nhan(f"Áp dụng: {luat}")
                    self.ghi_nhan(f"Thêm sự kiện: '{luat.ket_luan}'")
                buoc += 1  
        # Ghi nhận kết quả
        su_kien_moi_duoc_sinh = self.cac_su_kien - su_kien_ban_dau
        self.ghi_nhan(f"\nKết thúc suy diễn tiến")
        self.ghi_nhan(f"Sự kiện ban đầu: {sorted(su_kien_ban_dau)}")
        self.ghi_nhan(f"Sự kiện mới được sinh: {sorted(su_kien_moi_duoc_sinh)}")
        self.ghi_nhan(f"Tổng số sự kiện: {len(self.cac_su_kien)}")
        self.ghi_nhan(f"Số luật đã áp dụng: {len(luat_da_ap_dung)}")
        return self.cac_su_kien.copy()
    def suy_dien_lui(self, muc_tieu: str, do_sau: int = 0, duong_di: List[str] = None, 
                    da_tham: Set[str] = None) -> bool:
        """Suy diễn lùi với cơ chế tránh vòng lặp vô hạn"""
        if duong_di is None:
            duong_di = []
        if da_tham is None:
            da_tham = set()
        thut_le = "  " * do_sau
        muc_tieu_hien_tai = f"'{muc_tieu}'"
        # Kiểm tra chu kỳ
        if muc_tieu in duong_di:
            self.ghi_nhan(f"{thut_le} {muc_tieu_hien_tai} -Phát hiện chu kỳ")
            return False
        
        if muc_tieu in da_tham:
            self.ghi_nhan(f"{thut_le}{muc_tieu_hien_tai} - Có trong danh sách đã tham gia")
            return False
        duong_di.append(muc_tieu)
        da_tham.add(muc_tieu)
        # Kiểm tra nếu đã có trong sự kiện
        if muc_tieu in self.cac_su_kien:
            self.ghi_nhan(f"{thut_le}✓ {muc_tieu_hien_tai} -Sự kiện đã tồn tại trong hệ thống")
            duong_di.pop()
            return True
        # Tìm luật có thể áp dụng
        cac_luat_kha_dung = [luat for luat in self.cac_luat if luat.ket_luan == muc_tieu]
        if not cac_luat_kha_dung:
            self.ghi_nhan(f"{thut_le}⨯ {muc_tieu_hien_tai} -Không có luật nào có thể áp dụng")
            duong_di.pop()
            return False
        self.ghi_nhan(f"{thut_le}🔍 {muc_tieu_hien_tai} - Có {len(cac_luat_kha_dung)} Luật có thể áp dụng")
        for i, luat in enumerate(cac_luat_kha_dung, 1):
            self.ghi_nhan(f"{thut_le}  Luật {i}: {luat}")
            tat_ca_dieu_kien_dung = True
            for j, dieu_kien in enumerate(luat.dieu_kien, 1):
                self.ghi_nhan(f"{thut_le}    Điều kiện {j}: '{dieu_kien}'")
                if not self.suy_dien_lui(dieu_kien, do_sau + 2, duong_di.copy(), da_tham.copy()):
                    self.ghi_nhan(f"{thut_le} Không thỏa mãn điều kiện '{dieu_kien}'")
                    tat_ca_dieu_kien_dung = False
                    break
                else:
                    self.ghi_nhan(f"{thut_le} Đã thỏa mãn điều kiện '{dieu_kien}'")
            if tat_ca_dieu_kien_dung:
                self.cac_su_kien.add(muc_tieu)
                self.ghi_nhan(f"{thut_le} {muc_tieu_hien_tai} - Được chứng minh bởi luật {i}")
                duong_di.pop()
                return True
        self.ghi_nhan(f"{thut_le}⨯ {muc_tieu_hien_tai} - Không thể chứng minh")
        duong_di.pop()
        return False
    def kiem_tra_tinh_chat_luat(self) -> Dict[str, Any]:
        """Kiểm tra các tính chất của tập luật"""
        ket_qua = {
            "tong_so_luat": len(self.cac_luat),
            "tong_so_su_kien": len(self.cac_su_kien),
            "luat_trung_ket_luan": {},
            "luat_vong": []
        }
        # Kiểm tra luật trùng kết luận
        for luat in self.cac_luat:
            if luat.ket_luan not in ket_qua["luat_trung_ket_luan"]:
                ket_qua["luat_trung_ket_luan"][luat.ket_luan] = []
            ket_qua["luat_trung_ket_luan"][luat.ket_luan].append(luat)
        # Lọc chỉ giữ lại những kết luận có nhiều luật
        ket_qua["luat_trung_ket_luan"] = {kl: luat_list for kl, luat_list in ket_qua["luat_trung_ket_luan"].items() if len(luat_list) > 1}
        return ket_qua
    def reset_su_kien(self):
        self.cac_su_kien.clear()
    def luu_co_so_tri_thuc(self, ten_file: str) -> bool:
        try:
            data = {
                "cac_luat": [luat.to_dict() for luat in self.cac_luat],
                "cac_su_kien": list(self.cac_su_kien)
            }
            with open(ten_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            return False
    def tai_co_so_tri_thuc(self, ten_file: str) -> bool:
        try:
            with open(ten_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.cac_luat = {Luat.from_dict(luat_data) for luat_data in data["cac_luat"]}
            self.cac_su_kien = set(data["cac_su_kien"])
            return True
        except Exception as e:
            return False
class GiaoDienHeThong:
    def __init__(self, root):
        self.root = root
        self.may_suy_dien = MaySuyDien()
        self.thiet_lap_giao_dien()
        self.tai_du_lieu_vi_du()
    def thiet_lap_giao_dien(self):
        self.root.title("Demo chuẩn đoán bệnh sử dụng Suy diễn tiến & Suy diễn lùi")
        self.root.geometry("1200x800")
        self.root.configure(bg="#18aeee")
        # Main frame
        main_frame = tk.Frame(self.root, bg="#18aeee")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        left_frame = tk.Frame(main_frame, bg="#18aeee")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        right_frame = tk.Frame(main_frame, bg="#18aeee")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        rule_frame = tk.LabelFrame(left_frame, text="Danh sách luật", font=('Arial', 11, 'bold'),
                                 bg="#18aeee", fg='#2c3e50', padx=12, pady=12, bd=1, relief=tk.GROOVE)
        rule_frame.pack(fill=tk.X, pady=(0, 12))
        
        tk.Label(rule_frame, text="Điều kiện (cách nhau bằng dấu phẩy):", 
                font=('Arial', 10, 'bold'), bg="#18aeee", fg="#0f0f10").pack(anchor=tk.W)
        self.entry_dieu_kien = tk.Entry(rule_frame, width=50, font=('Arial', 10))
        self.entry_dieu_kien.pack(fill=tk.X, pady=(5, 10))
        tk.Label(rule_frame, text="Ví dụ: sốt, ho, đau họng", 
                font=('Arial', 8), bg="#18aeee", fg="#060606").pack(anchor=tk.W)
        
        tk.Label(rule_frame, text="Kết luận:", 
                font=('Arial', 10, 'bold'), bg="#18aeee", fg="#111111").pack(anchor=tk.W, pady=(10, 0))
        self.entry_ket_luan = tk.Entry(rule_frame, width=50, font=('Arial', 10))
        self.entry_ket_luan.pack(fill=tk.X, pady=(5, 12))
        
        rule_btn_frame = tk.Frame(rule_frame, bg="#18aeee")
        rule_btn_frame.pack(fill=tk.X)
        
        self.btn_them_luat = tk.Button(rule_btn_frame, text="Thêm luật", 
                                      font=('Arial', 9, 'bold'),
                                      bg='#27ae60', fg='white', padx=15, pady=6,
                                      command=self.them_luat)
        self.btn_them_luat.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_kiem_tra_luat = tk.Button(rule_btn_frame, text="Kiểm tra luật", 
                                         font=('Arial', 9, 'bold'),
                                         bg='#3498db', fg='white', padx=15, pady=6,
                                         command=self.kiem_tra_luat)
        self.btn_kiem_tra_luat.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_xoa_luat = tk.Button(rule_btn_frame, text="Xóa luật", 
                                     font=('Arial', 9, 'bold'),
                                     bg='#e74c3c', fg='white', padx=15, pady=6,
                                     command=self.xoa_luat)
        self.btn_xoa_luat.pack(side=tk.LEFT)
        
        # Danh sách luật với scrollbar
        list_frame = tk.Frame(rule_frame, bg="#18aeee")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        tk.Label(list_frame, text="Danh sách luật:", 
                font=('Arial', 10, 'bold'), bg="#18aeee", fg="#060606").pack(anchor=tk.W)
        # Tạo frame chứa listbox và scrollbar
        listbox_frame = tk.Frame(list_frame, bg="#18aeee")
        listbox_frame.pack(fill=tk.BOTH, expand=True, pady=(5, 0))
        
        self.listbox_luat = tk.Listbox(listbox_frame, height=6, font=('Arial', 9),
                                      bg='#f8f9fa', fg="#121213", selectbackground='#3498db')
        self.listbox_luat.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(listbox_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.listbox_luat.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.listbox_luat.yview)
        
        # QUẢN LÝ SỰ KIỆN
        fact_frame = tk.LabelFrame(left_frame, text="Danh sách sự kiện", font=('Arial', 11, 'bold'),
                                 bg="#18aeee", fg='#2c3e50', padx=12, pady=12, bd=1, relief=tk.GROOVE)
        fact_frame.pack(fill=tk.X, pady=(0, 12))
        
        fact_input_frame = tk.Frame(fact_frame, bg="#18aeee")
        fact_input_frame.pack(fill=tk.X, pady=(0, 10))
        
        tk.Label(fact_input_frame, text="Sự kiện:", 
                font=('Arial', 10, 'bold'), bg="#18aeee", fg='#2c3e50').pack(side=tk.LEFT)
        
        self.entry_su_kien = tk.Entry(fact_input_frame, font=('Arial', 10), width=20)
        self.entry_su_kien.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(8, 8))
        
        self.btn_them_su_kien = tk.Button(fact_input_frame, text="Thêm sự kiện", 
                                         font=('Arial', 9, 'bold'),
                                         bg='#27ae60', fg='white', padx=15, pady=5,
                                         command=self.them_su_kien)
        self.btn_them_su_kien.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_xoa_su_kien = tk.Button(fact_input_frame, text="Xóa Sự kiện", 
                                        font=('Arial', 9, 'bold'),
                                        bg='#e74c3c', fg='white', padx=15, pady=5,
                                        command=self.xoa_su_kien)
        self.btn_xoa_su_kien.pack(side=tk.LEFT)
        
        self.text_su_kien = scrolledtext.ScrolledText(fact_frame, height=4, width=40,
                                                     font=('Arial', 9),
                                                     bg='#f8f9fa', fg='#2c3e50')
        self.text_su_kien.pack(fill=tk.BOTH, expand=True)
        
        # SUY DIỄN LÙI
        backward_frame = tk.LabelFrame(left_frame, text="Chứng minh", font=('Arial', 11, 'bold'),
                                     bg="#18aeee", fg='#2c3e50', padx=12, pady=12, bd=1, relief=tk.GROOVE)
        backward_frame.pack(fill=tk.X)
        
        tk.Label(backward_frame, text="Mục tiêu cần chứng minh:", 
                font=('Arial', 10, 'bold'), bg="#18aeee", fg='#2c3e50').pack(anchor=tk.W)
        
        goal_frame = tk.Frame(backward_frame, bg='#ffffff')
        goal_frame.pack(fill=tk.X, pady=(8, 0))
        
        self.entry_muc_tieu = tk.Entry(goal_frame, font=('Arial', 10))
        self.entry_muc_tieu.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        
        self.btn_chung_minh = tk.Button(goal_frame, text="Suy diễn lùi", 
                                       font=('Arial', 9, 'bold'),
                                       bg="#5229b9", fg='white', padx=15, pady=6,
                                       command=self.chay_suy_dien_lui)
        self.btn_chung_minh.pack(side=tk.LEFT)
        
        # RIGHT FRAME - OUTPUT
        control_frame = tk.Frame(right_frame, bg="#18aeee")
        control_frame.pack(fill=tk.X, pady=(0, 12))
        
        self.btn_suy_dien_tien = tk.Button(control_frame, text="Suy diễn tiến", 
                                          font=('Arial', 10, 'bold'),
                                          bg='#27ae60', fg='white', padx=20, pady=8,
                                          command=self.chay_suy_dien_tien)
        self.btn_suy_dien_tien.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_kiem_tra_he_thong = tk.Button(control_frame, text="Kiểm Tra", 
                                             font=('Arial', 10, 'bold'),
                                             bg='#9b59b6', fg='white', padx=15, pady=8,
                                             command=self.kiem_tra_he_thong)
        self.btn_kiem_tra_he_thong.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_reset = tk.Button(control_frame, text="Rest sự kiện", 
                                  font=('Arial', 10, 'bold'),
                                  bg='#f39c12', fg='white', padx=15, pady=8,
                                  command=self.reset_su_kien)
        self.btn_reset.pack(side=tk.LEFT, padx=(0, 8))
        
        self.btn_xoa_log = tk.Button(control_frame, text="Xóa Trắng", 
                                    font=('Arial', 10, 'bold'),
                                    bg='#e74c3c', fg='white', padx=15, pady=8,
                                    command=self.xoa_log)
        self.btn_xoa_log.pack(side=tk.LEFT, padx=(0, 8))
        
        # KẾT QUẢ SUY DIỄN
        result_frame = tk.LabelFrame(right_frame, text="Kết Quả", 
                                   font=('Arial', 11, 'bold'),
                                   bg="#18aeee", fg='#2c3e50', padx=12, pady=12, 
                                   bd=1, relief=tk.GROOVE)
        result_frame.pack(fill=tk.BOTH, expand=True)
        
        self.text_log = scrolledtext.ScrolledText(result_frame, height=20, width=60,
                                                 font=('Consolas', 9),
                                                 bg='#2c3e50', fg='#ecf0f1')
        self.text_log.pack(fill=tk.BOTH, expand=True)
        
        # STATUS BAR
        self.bien_trang_thai = tk.StringVar()
        self.bien_trang_thai.set("Nhập luật và sự kiện để bắt đầu")
        status_bar = tk.Label(right_frame, textvariable=self.bien_trang_thai, 
                             relief=tk.SUNKEN, bg='#34495e', fg='#ecf0f1',
                             font=('Arial', 10, 'bold'), padx=10, pady=5, anchor=tk.W)
        status_bar.pack(fill=tk.X, pady=(12, 0))
    
    def them_luat(self):
        van_ban_dieu_kien = self.entry_dieu_kien.get().strip()
        ket_luan = self.entry_ket_luan.get().strip()
        
        if not van_ban_dieu_kien or not ket_luan:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ điều kiện và kết luận")
            return
        
        cac_dieu_kien = [dk.strip() for dk in van_ban_dieu_kien.split(',')]
        cac_dieu_kien = [dk for dk in cac_dieu_kien if dk]  # Loại bỏ chuỗi rỗng
        
        # Kiểm tra luật trùng
        if self.may_suy_dien.kiem_tra_luat_trung(cac_dieu_kien, ket_luan):
            messagebox.showwarning("Cảnh báo", "Luật này đã tồn tại trong hệ thống!")
            return
        
        # Thêm luật
        if self.may_suy_dien.them_luat(cac_dieu_kien, ket_luan):
            self.cap_nhat_danh_sach_luat()
            self.entry_dieu_kien.delete(0, tk.END)
            self.entry_ket_luan.delete(0, tk.END)
            self.bien_trang_thai.set(f"Đã thêm luật mới: Nếu {van_ban_dieu_kien} thì {ket_luan}")
        else:
            messagebox.showerror("Lỗi", "Không thể thêm luật vào hệ thống")
    
    def kiem_tra_luat(self):
        van_ban_dieu_kien = self.entry_dieu_kien.get().strip()
        ket_luan = self.entry_ket_luan.get().strip()
        
        if not van_ban_dieu_kien or not ket_luan:
            messagebox.showerror("Lỗi", "Vui lòng nhập điều kiện và kết luận để kiểm tra")
            return
        
        cac_dieu_kien = [dk.strip() for dk in van_ban_dieu_kien.split(',')]
        cac_dieu_kien = [dk for dk in cac_dieu_kien if dk]
        
        if self.may_suy_dien.kiem_tra_luat_trung(cac_dieu_kien, ket_luan):
            messagebox.showinfo("Kết quả kiểm tra", "Luật này ĐÃ TỒN TẠI trong hệ thống!")
        else:
            messagebox.showinfo("Kết quả kiểm tra", "Luật này CHƯA CÓ trong hệ thống. Có thể thêm mới.")
    
    def xoa_luat(self):
        lua_chon = self.listbox_luat.curselection()
        if not lua_chon:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn luật cần xóa từ danh sách")
            return
        chi_so = lua_chon[0]
        if 0 <= chi_so < len(self.may_suy_dien.cac_luat):
            # Lấy luật từ set (cần chuyển thành list để lấy theo index)
            luat_list = list(self.may_suy_dien.cac_luat)
            luat_can_xoa = luat_list[chi_so]
            if self.may_suy_dien.xoa_luat(luat_can_xoa.dieu_kien, luat_can_xoa.ket_luan):
                self.cap_nhat_danh_sach_luat()
                self.bien_trang_thai.set(f"✓ Đã xóa luật: {luat_can_xoa}")
            else:
                messagebox.showerror("Lỗi", "Không thể xóa luật khỏi hệ thống")
    def them_su_kien(self):
        su_kien = self.entry_su_kien.get().strip()
        if not su_kien:
            messagebox.showerror("Lỗi", "Vui lòng nhập sự kiện cần thêm")
            return
        if self.may_suy_dien.them_su_kien(su_kien):
            self.cap_nhat_hien_thi_su_kien()
            self.entry_su_kien.delete(0, tk.END)
            self.bien_trang_thai.set(f"✓ Đã thêm sự kiện: {su_kien}")
        else:
            messagebox.showwarning("Cảnh báo", f"Sự kiện '{su_kien}' đã tồn tại trong hệ thống!")
    def xoa_su_kien(self):
        su_kien = self.entry_su_kien.get().strip()
        if not su_kien:
            messagebox.showerror("Lỗi", "Vui lòng nhập sự kiện cần xóa")
            return
        if self.may_suy_dien.xoa_su_kien(su_kien):
            self.cap_nhat_hien_thi_su_kien()
            self.entry_su_kien.delete(0, tk.END)
            self.bien_trang_thai.set(f"Đã xóa sự kiện: {su_kien}")
        else:
            messagebox.showwarning("Cảnh báo", f"Sự kiện '{su_kien}' không tồn tại trong hệ thống!")
    
    def chay_suy_dien_tien(self):
        if not self.may_suy_dien.cac_luat:
            messagebox.showwarning("Cảnh báo", "Hệ thống chưa có luật nào! Vui lòng thêm luật trước.")
            return
        
        if not self.may_suy_dien.cac_su_kien:
            messagebox.showwarning("Cảnh báo", "Chưa có sự kiện nào! Vui lòng thêm sự kiện trước.")
            return
        
        self.may_suy_dien.suy_dien_tien()
        self.cap_nhat_hien_thi_log()
        self.cap_nhat_hien_thi_su_kien()
        self.bien_trang_thai.set("Đã hoàn thành suy diễn tiến ")
    def chay_suy_dien_lui(self):
        muc_tieu = self.entry_muc_tieu.get().strip()
        if not muc_tieu:
            messagebox.showerror("Lỗi", "Vui lòng nhập mục tiêu cần chứng minh")
            return
        self.may_suy_dien.xoa_nhat_ky()
        self.may_suy_dien.ghi_nhan("Đang thực hiện suy diễn lùi")
        self.may_suy_dien.ghi_nhan(f"Mục Tiêu: '{muc_tieu}'")
        self.may_suy_dien.ghi_nhan("")
        
        ket_qua = self.may_suy_dien.suy_dien_lui(muc_tieu)
        
        self.may_suy_dien.ghi_nhan("\n" + "="*50)
        if ket_qua:
            self.may_suy_dien.ghi_nhan(f"Kết Quả: '{muc_tieu}' đã được chứng minh !")
        else:
            self.may_suy_dien.ghi_nhan(f"Không thể chứng minh '{muc_tieu}'")
        self.may_suy_dien.ghi_nhan("Kết thúc suy diễn lùi")
        
        self.cap_nhat_hien_thi_log()
        self.cap_nhat_hien_thi_su_kien()
        
        if ket_qua:
            self.bien_trang_thai.set(f"Suy diễn lùi Thành Công: '{muc_tieu}' đã được chứng minh")
        else:
            self.bien_trang_thai.set(f" Suy diễn lùi Không thành công: Không thể chứng minh '{muc_tieu}'")
    
    def kiem_tra_he_thong(self):
        """Kiểm tra các tính chất của hệ thống"""
        ket_qua = self.may_suy_dien.kiem_tra_tinh_chat_luat()
        self.may_suy_dien.xoa_nhat_ky()
        self.may_suy_dien.ghi_nhan("Kiểm Tra")
        self.may_suy_dien.ghi_nhan(f"Tổng số luật: {ket_qua['tong_so_luat']}")
        self.may_suy_dien.ghi_nhan(f"Tổng số sự kiện: {ket_qua['tong_so_su_kien']}")
        self.may_suy_dien.ghi_nhan("")
        
        if ket_qua['luat_trung_ket_luan']:
            self.may_suy_dien.ghi_nhan("Kết luận trùng với nhiều luật:")
            for ket_luan, luat_list in ket_qua['luat_trung_ket_luan'].items():
                self.may_suy_dien.ghi_nhan(f"  '{ket_luan}' có {len(luat_list)} luật:")
                for luat in luat_list:
                    self.may_suy_dien.ghi_nhan(f"    - {luat}")
            self.may_suy_dien.ghi_nhan("")
        else:
            self.may_suy_dien.ghi_nhan("Không có kết luận nào bị trùng lặp giữa các luật")
        self.may_suy_dien.ghi_nhan("")
        self.cap_nhat_hien_thi_log()
        self.bien_trang_thai.set("Đã kiểm tra hệ thống - Xem kết quả chi tiết trong nhật ký")
    def reset_su_kien(self):
        self.may_suy_dien.reset_su_kien()
        self.cap_nhat_hien_thi_su_kien()
        self.bien_trang_thai.set("Đã reset tất cả sự kiện về trạng thái ban đầu")
    def xoa_log(self):
        self.may_suy_dien.xoa_nhat_ky()
        self.cap_nhat_hien_thi_log()
        self.bien_trang_thai.set("Đã xóa nhật ký suy diễn")
    
    def cap_nhat_danh_sach_luat(self):
        self.listbox_luat.delete(0, tk.END)
        for i, luat in enumerate(self.may_suy_dien.cac_luat, 1):
            self.listbox_luat.insert(tk.END, f"{i}. {luat}")
    def cap_nhat_hien_thi_su_kien(self):
        self.text_su_kien.delete(1.0, tk.END)
        danh_sach_su_kien = sorted(self.may_suy_dien.cac_su_kien)
        if danh_sach_su_kien:
            for su_kien in danh_sach_su_kien:
                self.text_su_kien.insert(tk.END, f"• {su_kien}\n")
        else:
            self.text_su_kien.insert(tk.END, "Chưa có sự kiện nào...")
    def cap_nhat_hien_thi_log(self):
        self.text_log.delete(1.0, tk.END)
        for thong_bao in self.may_suy_dien.nhat_ky_suy_dien:
            self.text_log.insert(tk.END, thong_bao + "\n")
        self.text_log.see(tk.END)
    def tai_du_lieu_vi_du(self):
        self.may_suy_dien.cac_luat.clear()
        self.may_suy_dien.reset_su_kien()
        cac_luat_vi_du = [
            (["sốt", "ho"], "cảm cúm"),
            (["sốt", "phát ban"], "sởi"),
            (["cảm cúm"], "bệnh nhẹ"),
            (["sởi"], "bệnh nặng"),
            (["bệnh nặng"], "cần nhập viện"),
            (["đau họng", "sổ mũi"], "viêm họng"),
            (["viêm họng", "sốt"], "viêm amidan"),
            (["sốt cao", "co giật"], "sốt xuất huyết"),
            (["bệnh nhẹ"], "cần nghỉ ngơi"),
            (["cần nhập viện"], "bệnh nguy hiểm")
        ]
        for dieu_kien, ket_luan in cac_luat_vi_du:
            self.may_suy_dien.them_luat(dieu_kien, ket_luan)
        # Thêm một số sự kiện ban đầu
        self.may_suy_dien.them_su_kien("sốt")
        self.may_suy_dien.them_su_kien("ho")
        self.may_suy_dien.them_su_kien("đau họng")
        
        self.cap_nhat_danh_sach_luat()
        self.cap_nhat_hien_thi_su_kien()
        self.bien_trang_thai.set("       Đã tải dữ liệu ví dụ về chuẩn đoán bệnh !")

def main():
    root = tk.Tk()
    app = GiaoDienHeThong(root)
    root.mainloop()
if __name__ == "__main__":
    main()