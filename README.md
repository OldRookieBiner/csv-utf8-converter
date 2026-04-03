# CSV UTF-8 Converter

批量将CSV文件转换为UTF-8编码的工具。

## 功能特性

- 支持单个或批量选择CSV文件
- 支持选择文件夹批量处理
- 自动检测源文件编码
- 支持UTF-8 with BOM（Excel兼容）和UTF-8 without BOM
- 多线程处理，不卡界面
- 进度条显示

## 使用方法

### 方式一：运行源码

```bash
pip install -r requirements.txt
python main.py
```

### 方式二：使用打包好的exe

直接运行 `dist/CSV_UTF8_Converter.exe`

## 依赖

- PySide6 >= 6.4.0
- chardet >= 5.0.0

## 界面预览

[在此添加界面截图]

## License

MIT