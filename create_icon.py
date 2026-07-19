from PIL import Image, ImageDraw
import os

def create_signature_icon():
    # Tạo image 256x256 pixels
    size = (256, 256)
    image = Image.new('RGB', size, 'white')
    draw = ImageDraw.Draw(image)
    
    # Màu chính (xanh dương chuyên nghiệp)
    primary_color = (0, 91, 150)  # Xanh đậm
    accent_color = (0, 122, 204)  # Xanh nhạt
    
    # Vẽ nền với gradient đơn giản
    for i in range(size[0]):
        for j in range(size[1]):
            # Gradient nhẹ từ trên xuống
            factor = j / size[1]
            r = int(primary_color[0] * (1 - factor) + 255 * factor)
            g = int(primary_color[1] * (1 - factor) + 255 * factor)
            b = int(primary_color[2] * (1 - factor) + 255 * factor)
            draw.point((i, j), fill=(r, g, b))
    
    # Vẽ hình chữ ký (biểu tượng bút và document)
    # Document background
    doc_width, doc_height = 180, 140
    doc_x = (size[0] - doc_width) // 2
    doc_y = (size[1] - doc_height) // 2 - 10
    
    # Vẽ document
    draw.rectangle([doc_x, doc_y, doc_x + doc_width, doc_y + doc_height], 
                   fill='white', outline=accent_color, width=4)
    
    # Vẽ các dòng text trong document
    line_height = 15
    for i in range(5):
        line_y = doc_y + 30 + i * line_height
        draw.line([doc_x + 20, line_y, doc_x + doc_width - 20, line_y], 
                  fill=(200, 200, 200), width=2)
    
    # Vẽ cây bút (biểu tượng chữ ký)
    pen_x, pen_y = doc_x + doc_width - 30, doc_y + 20
    # Thân bút
    draw.line([pen_x, pen_y, pen_x - 40, pen_y + 50], fill=primary_color, width=8)
    # Ngòi bút
    draw.polygon([(pen_x - 40, pen_y + 50), 
                  (pen_x - 35, pen_y + 45),
                  (pen_x - 30, pen_y + 55)], fill=(150, 150, 150))
    
    # Vẽ chữ ký (đường cong)
    signature_points = [
        (doc_x + 30, doc_y + doc_height - 30),
        (doc_x + 70, doc_y + doc_height - 40),
        (doc_x + 110, doc_y + doc_height - 35),
        (doc_x + 140, doc_y + doc_height - 25)
    ]
    for i in range(len(signature_points) - 1):
        draw.line([signature_points[i], signature_points[i + 1]], 
                  fill=primary_color, width=3)
    
    # Thêm text "PDF"
    draw.text((size[0] // 2, doc_y + doc_height + 20), "PDF", 
              fill=primary_color, anchor="mm")
    
    # Lưu các kích thước khác nhau cho icon
    sizes = [16, 32, 48, 64, 128, 256]
    icon_images = []
    
    for sz in sizes:
        resized_image = image.resize((sz, sz), Image.Resampling.LANCZOS)
        icon_images.append(resized_image)
    
    # Lưu file .ico
    icon_images[0].save(
        'app_icon.ico',
        format='ICO',
        sizes=[(sz, sz) for sz in sizes],
        append_images=icon_images[1:]
    )
    
    print("✅ Đã tạo file app_icon.ico thành công!")
    print(f"📁 Kích thước: {os.path.getsize('app_icon.ico')} bytes")

if __name__ == "__main__":
    create_signature_icon()