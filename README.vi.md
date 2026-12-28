# Xử lý tín hiệu số và ứng dụng trong viễn thông
[English](README.md) · [Français](README.fr.md) · [Nederlands](README.nl.md) · **Tiếng Việt**

Kim Phuc Tran · Giáo trình số hiệu đính năm 2026

[Sách tiếng Việt](textbook/Xu_ly_tin_hieu_so_va_vien_thong.pdf) · [Sách tiếng Anh](textbook/Digital_Signal_Processing_and_Telecommunications.pdf) · [Thực hành](https://kimphuctran.github.io/digital-signal-processing-telecommunications/?lang=vi)

Giáo trình gồm 24 chương và hai phụ lục. Đồ án so sánh ba phương án truyền mẫu gốc, đặc trưng hoặc cảnh báo qua cùng một tuyến QPSK–OFDM.

## Chương 19–24 · Tầng trộn Fourier và HCLM

Tín hiệu nào biến mất khi Transformer chỉ giữ phần thực của biến đổi Fourier hai chiều? Hãy di chuyển một xung, quan sát các hệ số rồi tìm bước cập nhật lớn nhất còn thỏa điều kiện về rủi ro.

[Mở phòng thực hành](https://kimphuctran.github.io/digital-signal-processing-telecommunications/research.html?lang=vi) · [Chạy trên Colab](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/Fourier_HCLM.ipynb) · [ATRAF / FATRAF (2022)](https://doi.org/10.1016/j.compind.2022.103692) · [HCLM v4 (2026)](https://arxiv.org/abs/2605.22940v4)

Thí nghiệm dùng mô hình rút gọn và dữ liệu mô phỏng để minh họa kiến trúc. Kết quả không đại diện cho hiệu năng đã công bố trong bài báo.

## Bài thực hành cuối kỳ · Truyền thông DSP và chất lượng quyết định

Bài thực hành song ngữ mới mở rộng tuyến cảm biến QPSK–OFDM tại commit `4ccb7fca`. Sinh viên so sánh raw, features và alarm trên cùng dữ liệu mô phỏng, khảo sát SNR, lượng tử hóa, mất gói, chi phí bất đối xứng và audit rủi ro độc lập minh họa HCLM. Có 8 seed (6.144 bản ghi đối chứng mỗi điều kiện), 4.096 bản ghi audit độc lập, 5 hình và 6 bài tập có lời giải. Tầng vật lý và hai PDF giáo trình 24 chương được giữ nguyên.

[Bài thực hành tiếng Việt](https://kimphuctran.github.io/digital-signal-processing-telecommunications/labs/decision_quality/Lab_VI.html) · [Bản tiếng Anh](https://kimphuctran.github.io/digital-signal-processing-telecommunications/labs/decision_quality/Lab_EN.html) · [Colab](https://colab.research.google.com/github/kimphuctran/digital-signal-processing-telecommunications/blob/master/notebooks/DSP_Decision_Quality_EN_VI.ipynb) · [Python, kết quả CSV và hình](labs/decision_quality/)

Toàn bộ dữ liệu là mô phỏng; thời gian phát tính theo cấu hình, không phải độ trễ công nghiệp đo được. Chi phí và ngưỡng rủi ro chỉ là giả định giảng dạy.

## Chạy thí nghiệm và biên dịch sách

Dùng Python 3.11 trở lên. Hai chương trình đầu tạo 20 hình và lưu kết quả vào `results.json` cùng `research_results.json`. Chương trình cuối in thời gian truyền, số lỗi và số ca bỏ sót mới.

```bash
python -m pip install -r requirements.txt
python labs/run_all.py
python labs/research.py
python labs/link_project.py
python labs/decision_quality/decision_link_lab.py --outdir labs/decision_quality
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
