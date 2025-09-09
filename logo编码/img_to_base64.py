import base64

# 1. 读取二进制模式的图片文件
with open("logo.png", "rb") as image_file:
    # 2. 进行base64编码
    encoded_string = base64.b64encode(image_file.read())

# 3. 将字节对象解码为UTF-8字符串（可选，如果你需要字符串形式）
# base64_str = encoded_string.decode('utf-8')
# print(base64_str)

# 4. 直接写入到文本文件
with open("output.txt", "w") as text_file:
    text_file.write(encoded_string.decode('utf-8'))