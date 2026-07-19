import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import hashlib
import os
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import serialization
from cryptography.exceptions import InvalidSignature
import json
from datetime import datetime

class EISignatureApp:
    def __init__(self, root):
        self.root = root
        self.root.title(" EI Digital Signature App")
        self.root.geometry("600x500")
        
        # Khởi tạo hoặc tải khóa
        self.private_key = None
        self.public_key = None
        self.load_or_generate_keys()
        
        self.setup_ui()
    
    def load_or_generate_keys(self):
        """Tạo hoặc tải cặp khóa RSA"""
        try:
            # Thử tải khóa từ file
            with open("private_key.pem", "rb") as f:
                self.private_key = serialization.load_pem_private_key(
                    f.read(),
                    password=None
                )
            with open("public_key.pem", "rb") as f:
                self.public_key = serialization.load_pem_public_key(f.read())
        except FileNotFoundError:
            # Tạo khóa mới nếu không tìm thấy
            self.private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048
            )
            self.public_key = self.private_key.public_key()
            
            # Lưu khóa
            with open("private_key.pem", "wb") as f:
                f.write(self.private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            with open("public_key.pem", "wb") as f:
                f.write(self.public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ))
    
    def setup_ui(self):
        """Thiết lập giao diện người dùng"""
        # Frame chính
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Tiêu đề
        title_label = ttk.Label(main_frame, text="EI Digital Signature App", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Chọn file
        ttk.Label(main_frame, text="Chọn file hóa đơn PDF:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.file_path = tk.StringVar()
        file_entry = ttk.Entry(main_frame, textvariable=self.file_path, width=50)
        file_entry.grid(row=2, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        browse_btn = ttk.Button(main_frame, text="Duyệt...", command=self.browse_file)
        browse_btn.grid(row=2, column=1, pady=5)
        
        # Frame cho các nút chức năng
        btn_frame = ttk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=20)
        
        sign_btn = ttk.Button(btn_frame, text="Ký số PDF", command=self.sign_pdf)
        sign_btn.grid(row=0, column=0, padx=10)
        
        verify_btn = ttk.Button(btn_frame, text="Xác thực chữ ký", command=self.verify_signature)
        verify_btn.grid(row=0, column=1, padx=10)
        
        clear_btn = ttk.Button(btn_frame, text="Xóa", command=self.clear_all)
        clear_btn.grid(row=0, column=2, padx=10)
        
        # Khu vực hiển thị thông tin
        info_frame = ttk.LabelFrame(main_frame, text="Thông tin", padding="10")
        info_frame.grid(row=4, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        self.info_text = tk.Text(info_frame, height=15, width=70)
        scrollbar = ttk.Scrollbar(info_frame, orient="vertical", command=self.info_text.yview)
        self.info_text.configure(yscrollcommand=scrollbar.set)
        
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Cấu hình grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(4, weight=1)
        info_frame.columnconfigure(0, weight=1)
        info_frame.rowconfigure(0, weight=1)
    
    def browse_file(self):
        """Chọn file Hóa đơn PDF"""
        filename = filedialog.askopenfilename(
            title="Chọn file PDF",
            filetypes=[("PDF files", "*.pdf")]
        )
        if filename:
            self.file_path.set(filename)
            self.log_info(f"Đã chọn file: {os.path.basename(filename)}")
    
    def calculate_file_hash(self, file_path):
        """Tính toán hash của file PDF"""
        sha256_hash = hashlib.sha256()
        with open(file_path, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.digest()
    
    def sign_pdf(self):
        """Ký số file PDF"""
        if not self.file_path.get():
            messagebox.showerror("Lỗi", "Vui lòng chọn file PDF!")
            return
        
        try:
            # Tính hash của file
            file_hash = self.calculate_file_hash(self.file_path.get())
            
            # Ký hash bằng private key
            signature = self.private_key.sign(
                file_hash,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            # Tạo file signature
            signature_file = self.file_path.get() + ".sig"
            signature_data = {
                "original_file": os.path.basename(self.file_path.get()),
                "signature": signature.hex(),
                "hash_algorithm": "SHA256",
                "timestamp": datetime.now().isoformat(),
                "public_key": self.public_key.public_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PublicFormat.SubjectPublicKeyInfo
                ).decode('utf-8')
            }
            
            with open(signature_file, 'w') as f:
                json.dump(signature_data, f, indent=2)
            
            self.log_info("✅ KÝ SỐ THÀNH CÔNG!")
            self.log_info(f"File gốc: {os.path.basename(self.file_path.get())}")
            self.log_info(f"File chữ ký: {os.path.basename(signature_file)}")
            self.log_info(f"Thuật toán hash: SHA256")
            self.log_info(f"Thời gian ký: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            self.log_info(f"Hash: {file_hash.hex()[:64]}...")
            
            messagebox.showinfo("Thành công", "Ký số thành công!")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi ký số: {str(e)}")
    
    def verify_signature(self):
        """Xác thực chữ ký số"""
        if not self.file_path.get():
            messagebox.showerror("Lỗi", "Vui lòng chọn file PDF!")
            return
        
        try:
            # Tìm file signature
            signature_file = self.file_path.get() + ".sig"
            if not os.path.exists(signature_file):
                messagebox.showerror("Lỗi", "Không tìm thấy file chữ ký!")
                return
            
            # Đọc file signature
            with open(signature_file, 'r') as f:
                signature_data = json.load(f)
            
            # Tính hash file hiện tại
            current_hash = self.calculate_file_hash(self.file_path.get())
            
            # Tải public key từ signature data
            public_key = serialization.load_pem_public_key(
                signature_data['public_key'].encode('utf-8')
            )
            
            # Xác thực chữ ký
            public_key.verify(
                bytes.fromhex(signature_data['signature']),
                current_hash,
                padding.PSS(
                    mgf=padding.MGF1(hashes.SHA256()),
                    salt_length=padding.PSS.MAX_LENGTH
                ),
                hashes.SHA256()
            )
            
            self.log_info("✅ XÁC THỰC THÀNH CÔNG!")
            self.log_info("Chữ ký hợp lệ!")
            self.log_info(f"File: {signature_data['original_file']}")
            self.log_info(f"Thời gian ký: {signature_data['timestamp']}")
            self.log_info(f"File không bị thay đổi sau khi ký")
            
            messagebox.showinfo("Thành công", "Xác thực chữ ký thành công!")
            
        except InvalidSignature:
            self.log_info("❌ XÁC THỰC THẤT BẠI!")
            self.log_info("Chữ ký không hợp lệ!")
            self.log_info("File có thể đã bị thay đổi sau khi ký")
            messagebox.showerror("Lỗi", "Chữ ký không hợp lệ!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Lỗi khi xác thực: {str(e)}")
    
    def log_info(self, message):
        """Hiển thị thông tin vào text widget"""
        self.info_text.insert(tk.END, message + "\n")
        self.info_text.see(tk.END)
        self.root.update()
    
    def clear_all(self):
        """Xóa tất cả thông tin"""
        self.file_path.set("")
        self.info_text.delete(1.0, tk.END)
        self.log_info("Đã xóa thông tin. Sẵn sàng cho file mới...")

def main():
    root = tk.Tk()
    app = EISignatureApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()