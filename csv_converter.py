import codecs


def detect_encoding(file_path):
    encodings_to_try = ['utf-8', 'gbk', 'gb2312', 'gb18030', 'big5', 'latin-1']

    with open(file_path, 'rb') as f:
        raw_data = f.read()

    if raw_data.startswith(b'\xff\xfe') or raw_data.startswith(b'\xfe\xff'):
        return 'utf-16', 1.0

    if raw_data.startswith(b'\xef\xbb\xbf'):
        return 'utf-8-sig', 1.0

    for encoding in encodings_to_try:
        try:
            raw_data.decode(encoding)
            return encoding, 0.8
        except (UnicodeDecodeError, LookupError):
            continue

    for encoding in encodings_to_try:
        try:
            with codecs.open(file_path, 'r', encoding=encoding) as f:
                f.read()
            return encoding, 0.7
        except (UnicodeDecodeError, LookupError):
            continue

    return 'gbk', 0.5


def try_read_with_encodings(file_path, encodings):
    for encoding in encodings:
        try:
            with open(file_path, 'r', encoding=encoding) as f:
                content = f.read()
            return content, encoding
        except (UnicodeDecodeError, LookupError):
            continue

    detected, conf = detect_encoding(file_path)
    try:
        with open(file_path, 'r', encoding=detected) as f:
            content = f.read()
        return content, detected
    except (UnicodeDecodeError, LookupError):
        with open(file_path, 'rb') as f:
            raw = f.read()
        try:
            return raw.decode('gbk', errors='ignore'), 'gbk'
        except:
            return raw.decode('utf-8', errors='ignore'), 'utf-8'


def convert_to_utf8(source_path, target_path, encoding_with_bom=False):
    encodings_to_try = ['utf-8', 'gbk', 'gb2312', 'gb18030', 'big5', 'latin-1']

    content, detected_encoding = try_read_with_encodings(source_path, encodings_to_try)

    if encoding_with_bom:
        utf8_bom = '\ufeff'
        content = utf8_bom + content

    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(content)

    return detected_encoding