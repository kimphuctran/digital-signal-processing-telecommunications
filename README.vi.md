# Xử lý tín hiệu số và ứng dụng trong viễn thông
[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

Kim Phuc Tran · Giáo trình số hiệu đính năm 2026

[Sách tiếng Việt](textbook/Xu_ly_tin_hieu_so_va_vien_thong.pdf) · [Sách tiếng Anh](textbook/Digital_Signal_Processing_and_Telecommunications.pdf) · [Thực hành](https://kimphuctran.github.io/digital-signal-processing-telecommunications/?lang=vi)

Giáo trình gồm 24 chương và hai phụ lục. Đồ án so sánh ba phương án truyền mẫu gốc, đặc trưng hoặc cảnh báo qua cùng một tuyến QPSK–OFDM.

## Chương 19–24 · Tầng trộn Fourier và HCLM

Tín hiệu nào biến mất khi Transformer chỉ giữ phần thực của biến đổi Fourier hai chiều? Hãy di chuyển một xung, quan sát các hệ số rồi tìm bước cập nhật lớn nhất còn thỏa điều kiện về rủi ro.

[Mở phòng thực hành](https://kimphuctran.github.io/digital-signal-processing-telecommunications/research.html?lang=vi) · [Chạy trên Colab](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/Fourier_HCLM.ipynb) · [ATRAF / FATRAF (2022)](https://doi.org/10.1016/j.compind.2022.103692) · [HCLM v4 (2026)](https://arxiv.org/abs/2605.22940v4)

Thí nghiệm dùng mô hình rút gọn và dữ liệu mô phỏng để minh họa kiến trúc. Kết quả không đại diện cho hiệu năng đã công bố trong bài báo.

## Chạy thí nghiệm và biên dịch sách

Dùng Python 3.11 trở lên. Hai chương trình đầu tạo 20 hình và lưu kết quả vào `results.json` cùng `research_results.json`. Chương trình cuối in thời gian truyền, số lỗi và số ca bỏ sót mới.

```bash
python -m pip install -r requirements.txt
python labs/run_all.py
python labs/research.py
python labs/link_project.py
```

Bản điện tử do tác giả công bố dùng lớp LaTeX cho sách chuyên khảo của Springer Nature. Lấy `SNmono.cls` từ [mẫu chính thức](https://www.overleaf.com/latex/templates/template-for-springer-nature-monographs/jkmjvjrkqrpb) và đặt vào `src/`. Gói này không phân phối lại lớp đó. Cài XeLaTeX, các gói trong `src/monograph.tex` cùng bộ phông Liberation Serif, Sans và Mono, rồi chạy `python src/build.py` từ thư mục gốc.

## Quá trình giảng dạy và công bố

Tôi giảng dạy học phần này từ năm 2009 đến năm 2012, tiếp tục biên soạn và hoàn thiện giáo trình trong giai đoạn 2013–2018. Năm 2026, tôi hiệu đính nội dung, cập nhật tài liệu tham khảo và công bố bản điện tử.

## Các học phần đã giảng dạy tại Việt Nam

Từ năm 2009 đến năm 2018, tôi giảng dạy các học phần sau tại Trường Đại học Phan Châu Trinh (PCT) và Trường Đại học Đông Á (UDA).

- [Toán kỹ thuật](https://github.com/kimphuctran/engineering-mathematics)
- [Lý thuyết mạch](https://github.com/kimphuctran/automatic-control-theory/tree/master/circuit-theory)
- [Lý thuyết điều khiển tự động](https://github.com/kimphuctran/automatic-control-theory)
- [Thiết bị điều khiển tự động công nghiệp](https://github.com/kimphuctran/industrial-automatic-control-devices)
- [Xử lý tín hiệu số và ứng dụng trong viễn thông (bao gồm lý thuyết thông tin)](https://github.com/kimphuctran/digital-signal-processing-telecommunications)
