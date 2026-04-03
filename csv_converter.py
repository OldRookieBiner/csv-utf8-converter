import chardet


def detect_encoding(file_path):
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        result = chardet.detect(raw_data)
        encoding = result['encoding']
        confidence = result['confidence']

        if encoding is None:
            return 'gbk', 0

        encoding_lower = encoding.lower()
        if 'gb' in encoding_lower or 'gbk' in encoding_lower:
            return 'gbk', confidence
        elif 'utf' in encoding_lower or 'ascii' in encoding_lower:
            return 'utf-8', confidence
        elif 'gb18030' in encoding_lower:
            return 'gb18030', confidence

        return encoding, confidence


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