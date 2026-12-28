% Truyền thông DSP: từ cảm biến công nghiệp đến quyết định kiểm tra có quản trị
% Bài thực hành — Bản tiếng Việt
% 28/12/2026

> **Chỉ sử dụng dữ liệu mô phỏng.** Bài tập mở rộng [mã nguồn tại commit 4ccb7fca](https://github.com/kimphuctran/digital-signal-processing-telecommunications/blob/4ccb7fca/labs/link_project.py); Git blob `dd085450009c196191c3b04a4dfc2f742fb02a4f`. Đây không phải thí nghiệm đo đạc công nghiệp hay dệt may. Mã gốc và hai PDF giáo trình được giữ nguyên; đây là bài thực hành bổ sung. Các mức chi phí và giới hạn rủi ro là giả định giảng dạy, không phải yêu cầu được xác minh của một dây chuyền thực.

## 1. Mục tiêu và cách thực hành

Trong 2–3 giờ, sinh viên cần đọc được từ ADC có dấu, tính đặc trưng FFT, suy ra thời gian phát gói QPSK–OFDM, phân biệt tổn thất do lượng tử hóa và kênh truyền, tính sai số quyết định và chi phí bất đối xứng, rồi kiểm tra một cập nhật có được chấp nhận theo giới hạn rủi ro thống kê hay không.

Mở notebook độc lập kèm theo bằng Colab hoặc chạy `python decision_link_lab.py` tại thư mục bài thực hành. Mô phỏng đầy đủ gồm 8 seed khám phá (101–108), mỗi seed 768 bản ghi độc lập, tức 6.144 bản ghi nguồn chung cho mỗi điều kiện; tập huấn luyện dùng seed 31 (2.000 bản ghi), audit độc lập dùng seed 88001 (4.096 bản ghi). Trong cùng một seed, raw, features và alarm sử dụng đúng cùng tín hiệu và nhãn. Xem `results/config.json` để biết cấu hình chính xác.

## 2. Nguồn tín hiệu và quy tắc quyết định chung

Mỗi bản ghi gồm 160 mẫu trong 10 ms, lấy mẫu ở 16 kHz. Nhãn lỗi tiềm ẩn **được sinh bằng mô phỏng**, có xác suất 0,20. Tín hiệu là

$$x[j]=0.35\cos(2\pi 1000j/16000+\phi_1)+a\cos(2\pi 2000j/16000+\phi_2)+\eta[j],$$

trong đó các pha ngẫu nhiên đều và độc lập, $a=U(0.03,0.17)+0.09Y$ và $\eta\sim N(0,0.04^2)$. Nguồn gốc lượng tử hóa tín hiệu bằng ADC 12 bit có dấu; tín hiệu số khôi phục là $q/2048$, với $q$ là số nguyên có dấu đã giới hạn miền. Nhãn không được định nghĩa bằng cách áp ngưỡng lên tín hiệu đo: hai lớp cố ý chồng lấn nhau.

Độ phân giải FFT là $16000/160=100$ Hz. Bốn đặc trưng gồm RMS và biên độ phổ một phía tại các bin 10, 20, 30 (1, 2 và 3 kHz). Điểm số chung là đặc trưng thứ ba (2 kHz):

$$s=\frac{2}{160}|X[20]|,\qquad d_\tau=\mathbf{1}\{s\ge\tau\}.$$

Quyết định 1 là yêu cầu kiểm tra, không phải bằng chứng chắc chắn có lỗi. Huấn luyện ngưỡng trên đặc trưng gốc 16 bit bằng lưới 0,12–0,22 và sai số phân loại thông thường: ngưỡng hiện hành được cố định ở 0,15, ngưỡng ứng viên ở 0,17. Không tối ưu riêng bộ phân loại, đặc trưng hoặc ngưỡng cho từng chế độ. Với độ phân giải mặc định, vị trí tính điểm khác nhau: phía nhận raw, phía nhận features, hoặc phía cảm biến đối với alarm.

![Tín hiệu và phổ FFT. Hai cửa sổ chỉ minh họa hai nhãn mô phỏng, không đại diện cho mức phân tách cả quần thể.](figures/05_source_fft.png)

## 3. Biểu diễn dữ liệu và tầng vật lý

| Chế độ | Thông tin được truyền | Quyết định tại đầu nhận |
|:---|:---|:---|
| Raw | 160 từ ADC có dấu, mặc định 12 bit | Giải mã bù hai, khôi phục tín hiệu, tính biên độ 2 kHz, áp ngưỡng |
| Features | 4 đặc trưng điểm cố định không dấu, mặc định 16 bit | Giải mã đặc trưng thứ ba, áp ngưỡng |
| Alarm | Một bit ngữ nghĩa được gửi trong một byte vật lý | Byte khác 0 được hiểu là yêu cầu kiểm tra |

Alarm không cho phép đổi ngưỡng ở đầu nhận hay chẩn đoán theo phổ/tín hiệu đã mất. Raw giữ được dạng sóng lấy mẫu nhưng không phục hồi hoàn toàn tín hiệu tương tự ban đầu. Features giữ bốn đại lượng mô tả chứ không giữ dạng sóng. Giá trị của khả năng phân tích lại này **chưa được định lượng** bởi tác vụ áp ngưỡng cố định.

Tất cả chế độ sử dụng tầng vật lý **không thay đổi**: OFDM 64 điểm, 48 sóng mang dữ liệu và 4 pilot, QPSK (2 bit mã hóa/sóng mang dữ liệu), tiền tố chu kỳ 8 mẫu, băng gốc phức 500 ksample/s, mã Hamming(7,4), 2 byte số thứ tự và 2 byte CRC-16. Kênh đa đường tĩnh chuẩn hóa $h=[1,0,0,0.35]/\sqrt{1+0.35^2}$, đồng bộ hoàn hảo và cân bằng với kênh đã biết. AWGN phức có phương sai tổng $10^{-\mathrm{SNR}_{dB}/10}$ đối với ký hiệu QPSK năng lượng đơn vị; SNR quét là thông số danh định trên sóng mang, không phải SNR đo được hoặc $E_b/N_0$. SNR sau cân bằng phụ thuộc độ lợi từng sóng mang.

Với tải hữu ích $P$ byte:

$$B=8(P+4),\quad B_c=7B/4,\quad L=\left\lceil B_c/96\right\rceil,\quad T_{air}=L\frac{64+8}{500000}\times1000\ \mathrm{ms}.$$

| Chế độ | Tải (byte) | Bit khung trước mã hóa | Bit mã hóa | Ký hiệu OFDM | Phát (ms) | Thu mẫu + phát (ms) |
|:---|---:|---:|---:|---:|---:|---:|
| Raw | 240 | 1952 | 3416 | 36 | 5,184 | 15,184 |
| Features | 8 | 96 | 168 | 2 | 0,288 | 10,288 |
| Alarm | 1 | 40 | 70 | 1 | 0,144 | 10,144 |

Tỷ số thời gian phát raw/features = 18, raw/alarm = 36. Đây là thời lượng suy ra từ cấu hình, không phải độ trễ đầu cuối đo được. Chưa tính preamble, MAC, xếp hàng, truyền lại, thời gian xử lý, tuần tự hóa bên ngoài khung, đồng bộ đồng hồ và kiểm tra thực tế. Ba gói mặc định đều có thời gian phát nhỏ hơn chu kỳ thu mẫu 10 ms trong mô hình kênh riêng biệt này.

## 4. Thiết kế đối chứng và chỉ số

Quét SNR = 0, 4, 8, 12, 16, 20 dB và một trường hợp không nhiễu ở độ rộng bit mặc định. Tại 12 dB, tạo thêm mất gói Bernoulli độc lập với xác suất 0, 1%, 5%, 10%. Một số ngẫu nhiên đều cho mỗi bản ghi, được dùng lại giữa các chế độ và các mức mất gói, tạo đối chứng ghép cặp và lồng nhau. Nhiễu vật lý sinh độc lập giữa các luồng seed theo chế độ/điều kiện; hai gói alarm đối chứng ngưỡng cũ/mới dùng cùng số ngẫu nhiên để so sánh. CRC không hợp lệ hoặc mất gói đều kích hoạt yêu cầu kiểm tra. Không truyền lại hay điền giá trị gói thiếu. CRC không đảm bảo phát hiện hoàn hảo; không thấy lỗi lọt CRC trong sweep danh định không đồng nghĩa xác suất bằng 0.

Thí nghiệm lượng tử hóa tách riêng suy giảm độ chính xác trên cùng dữ liệu ADC 12 bit ban đầu: raw 4/8/12 bit, bốn từ features 4/8/16 bit và alarm cố định 1 bit ngữ nghĩa. Raw dùng hệ số $2^{b-1}$, làm tròn, giới hạn miền có dấu và mã bù hai. Features dùng $Q_b(v)=\mathrm{round}[(2^b-1)\,\mathrm{clip}(v,0,1)]/(2^b-1)$. So sánh trường hợp không nhiễu và 12 dB trên cùng bản ghi. Thay đổi bit làm thay đổi cả độ dài tải/khung; điều kiện không nhiễu giúp tách sai số biểu diễn, còn điều kiện có nhiễu bao gồm ảnh hưởng độ dài khung. Trong dữ liệu này, raw 12 bit và features 16 bit cho cùng quyết định không nhiễu; đó không phải định lý cho mọi đầu vào.

Với mỗi seed, báo cáo sai số $=(FN+FP)/n$, tỷ lệ bỏ sót FNR $=FN/n_+$, tỷ lệ báo kiểm tra không cần thiết FPR $=FP/n_-$, tình trạng gói không dùng được, BER sau giải mã Hamming, EVM và tỷ lệ loại CRC. Trung bình và SD mẫu giữa các seed mô tả độ phân tán Monte Carlo, **không phải khoảng tin cậy**. Chênh lệch ghép cặp được tính bên trong từng seed (chế độ trừ features). Tình trạng không dùng được là hợp của loại CRC và mất gói bổ sung, không phải tổng hai tỷ lệ.

## 5. Kết quả mô phỏng chất lượng quyết định

### Cấu hình bit mặc định, SNR 12 dB và không mất gói bổ sung

| Chế độ | Sai quyết định (%) | FNR (%) | FPR (%) | Loại CRC (%) | Chi phí giả định/bản ghi |
|:---|---:|---:|---:|---:|---:|
| Raw | 11,30 | 32,62 | 5,89 | 4,51 | 0,9767 |
| Features | 8,14 | 33,48 | 1,71 | 0,42 | 0,7062 |
| Alarm | 7,96 | 33,82 | 1,40 | 0,08 | 0,7022 |

Tại 12 dB, chênh lệch ghép cặp raw–features là +3,158 điểm phần trăm (SD giữa seed 0,581 đpt); alarm–features là −0,179 đpt (SD 0,208 đpt). Không nên xem việc alarm có tỷ lệ sai trung bình nhỏ hơn là đủ bằng chứng về ưu thế trong công nghiệp. Tác vụ nguồn chỉ cần một điểm số; gói raw dài tiếp xúc với nhiều lỗi bit hơn, do đó fallback kiểm tra xảy ra thường xuyên hơn. FNR raw thấp hơn một phần do fallback an toàn, không phải khả năng chẩn đoán tốt hơn. Từ 16 dB trở lên trong mô phỏng, cả ba có sai số trung bình 7,94% và FNR trung bình vẫn 33,97%. Đây là sai số còn lại của nguồn/ngưỡng, không phải sai số kênh.

![Quét SNR; trung bình ± SD giữa 8 seed.](figures/01_snr.png)

Ở 8 dB, tỷ lệ loại CRC lần lượt là 99,27%, 24,01% và 12,74%. FNR raw gần bằng 0 vì gần như mọi bản ghi đều phải kiểm tra, nhưng FPR tới 99,45%; đây không phải khả năng phân biệt tốt. Ở 0 dB raw và features yêu cầu kiểm tra mọi bản ghi. Dây chuyền thật có thể không đủ công suất kiểm tra cho chính sách fallback này.

### Mất gói bổ sung tại 12 dB

| Xác suất mất gói | Sai raw (%) | Sai features (%) | Sai alarm (%) |
|---:|---:|---:|---:|
| 0% | 11,30 | 8,14 | 7,96 |
| 1% | 11,88 | 8,77 | 8,59 |
| 5% | 15,04 | 11,96 | 11,80 |
| 10% | 18,51 | 15,66 | 15,49 |

Với mất gói bổ sung 10%, tỷ lệ gói không dùng được là 14,80% raw, 11,08% features và 10,76% alarm; tần suất mất gói thực tế là một kết quả ngẫu nhiên hữu hạn. FNR có thể *giảm* trong khi tổng sai và tải kiểm tra tăng. Nếu mất gói độc lập và gói thiếu luôn kích hoạt kiểm tra, các tỷ lệ lý thuyết là $FNR_p=(1-p)FNR_0$ và $FPR_p=p+(1-p)FPR_0$; số đếm thực nghiệm biến động.

![Mất gói bổ sung tại 12 dB.](figures/02_packet_loss.png)

### Lượng tử hóa và độ phơi nhiễm của khung

| Chế độ | Bit/giá trị | Phát (ms) | Sai không nhiễu (%) | Sai tại 12 dB (%) |
|:---|---:|---:|---:|---:|
| Raw | 4 | 1,872 | 8,58 | 9,78 |
| Raw | 8 | 3,456 | 7,96 | 10,16 |
| Raw | 12 | 5,184 | 7,94 | 11,30 |
| Features | 4 | 0,144 | 8,58 | 8,64 |
| Features | 8 | 0,288 | 7,94 | 8,11 |
| Features | 16 | 0,288 | 7,94 | 8,14 |
| Alarm | 1 ngữ nghĩa | 0,144 | 7,94 | 7,96 |

Giảm raw từ 12 xuống 4 bit làm thay đổi khoảng 1,94% quyết định trước kênh so với đặc trưng 16 bit danh định, trong khi tỷ lệ loại CRC ở 12 dB giảm từ 4,51% xuống 1,63%. Sai số có nhiễu giảm dù sai số không nhiễu tăng. Vì vậy phải tách độ chính xác biểu diễn và độ bền truyền thông. Features 8 và 16 bit có thời gian phát giống nhau do đệm đủ ký hiệu OFDM; số bit mã hóa thuộc phần CRC bảo vệ khác nhau, nên cùng thời gian phát không có nghĩa cùng xác suất bị loại.

![Lượng tử hóa: cùng nguồn, hai điều kiện kênh. Alarm cố định một bit ngữ nghĩa, không phải lượng tử hóa đại lượng liên tục thông thường.](figures/03_quantization.png)

## 6. Chi phí minh họa và giới hạn rủi ro HCLM

Chi phí mỗi bản ghi theo đơn vị quy ước giảng dạy:
$$C=10\mathbf{1}\{FN\}+1\mathbf{1}\{FP\}+0.05T_{air}+0.25\mathbf{1}\{\text{gói không dùng được}\}.$$
Hạng cuối là chi phí xử lý bổ sung do fallback, ngoài phạt báo kiểm tra nhầm. Kiểm tra đúng bản ghi có lỗi không được tính chi phí riêng trong mô hình đơn giản này. Không có đo năng lượng, giá nhân công hay đơn vị tiền thật. Dùng `cost_sensitivity.csv` để khảo sát phạt FN 1/5/10/20 và giá thời gian phát 0/0,05/0,2 mỗi ms. Ví dụ ở 12 dB, không mất gói bổ sung, nếu giá FN = 20 và giá phát = 0,05 thì features có chi phí 1,3833 và alarm 1,3858; thứ tự mặc định đảo chiều. Chi phí kỳ vọng thấp không thay thế giới hạn rủi ro.

Để minh họa quản trị, cố định một chính sách tham chiếu hiện hành chung $A$ (điểm đặc trưng cục bộ 16 bit danh định, ngưỡng 0,15, không qua kênh) và ứng viên thu được $B_m$ (ngưỡng 0,17) cho từng chế độ. Đây là đối chứng giảng dạy bảo thủ, không phải khẳng định kiến trúc không qua kênh là hệ thống hiện hành trong nhà máy. Định nghĩa
$$H_m=\mathbf{1}\{A=Y,B_m\ne Y\},\qquad R_m=\mathbf{1}\{A\ne Y,B_m=Y\}.$$
Chênh lệch sai số ghép cặp $\Delta_m=\Pr(H_m=1)-\Pr(R_m=1)$, bất kể tương quan. Với số đếm $k,n$, cận Clopper–Pearson một phía từ phân vị beta $U(k,n)=\mathrm{Beta}^{-1}(1-\alpha';k+1,n-k)$ và $L(k,n)=\mathrm{Beta}^{-1}(\alpha';k,n-k+1)$, xử lý riêng các biên 0/1.

Kiểm tra các giới hạn *minh họa* xác định trước trên một tập audit mô phỏng độc lập:

* $U(H_m)\le 0.05$: xác suất chuyển từ quyết định đúng sang sai không điều kiện;
* $U(FNR_m)\le 0.25$: mẫu số chỉ gồm nhãn lỗi thật trong mô phỏng;
* $U(H_m)-L(R_m)\le 0$: sai số tổng không tăng so với đối chứng.

Dùng $\alpha'=0.05/9$ cho chín cận một phía đồng thời, ba cận mỗi chế độ. Bonferroni không đòi hỏi các chế độ hay các số đếm ghép cặp độc lập với nhau. Độ bao phủ nhị thức chính xác giả định các bản ghi độc lập dưới mô hình tổng thể mô phỏng cố định; cận không áp dụng trực tiếp khi có drift, mất gói theo cụm, nhà máy mới hoặc điều chỉnh hậu kiểm. Audit một lần tại 12 dB, 2% mất gói bổ sung iid; ứng viên được chọn từ tập huấn luyện độc lập. Trong 4.096 bản ghi audit có 783 nhãn lỗi. Tham chiếu có sai số 16,38%, FNR 21,58%.

| Chế độ | Sai audit (%) | Sai mới / sửa đúng | Cận trên sai mới (%) | FNR điểm / cận trên (%) | Cận trên chênh lệch (đpt) | Quyết định |
|:---|---:|:---|---:|:---|---:|:---|
| Raw | 12,45 | 288 / 449 | 8,11 | 34,74 / 39,20 | −1,65 | HOLD |
| Features | 9,30 | 170 / 460 | 5,007 | 35,12 / 39,60 | −5,00 | HOLD |
| Alarm | 9,13 | 165 / 462 | 4,87 | 35,25 / 39,73 | −5,18 | HOLD |

Cận sai mới của features là 0,050074, hơi **vượt** 0,05; không làm tròn rồi mới quyết định đạt/trượt. Cả ba đạt điều kiện sai số tổng nhưng trượt điều kiện bỏ sót có điều kiện. HOLD nghĩa là không cấp quyền triển khai ứng viên dựa trên thí nghiệm này; giữ tham chiếu để so sánh, điều tra/huấn luyện bằng dữ liệu tách riêng, yêu cầu đánh giá của con người và audit mới. Kết quả cũng không chứng nhận chính sách tham chiếu. Không thử lặp lại trên cùng audit cho đến khi đạt.

![Đánh đổi thời gian phát–sai số và độ lệch của cận audit so với giới hạn tương ứng; dương nghĩa là vi phạm.](figures/04_tradeoff_audit.png)

## 7. Bài tập và lời giải

### Bài 1 — Tính thời gian OFDM

Suy ra thời gian phát raw và alarm; giải thích vì sao một bit ngữ nghĩa alarm không có thời gian phát bằng 1/1920 raw. Tính thời gian phát bốn features 4 bit.

**Lời giải.** Raw: $P=160\times12/8=240$ B, $B=1952$, $B_c=3416$ và $L=36$; 36 × 0,144 = 5,184 ms. Alarm: $P=1$ B, $B=40$, $B_c=70$, $L=1$; 0,144 ms. Header, CRC, Hamming và padding chiếm tỷ trọng lớn ở gói nhỏ. Bốn features 4 bit: P = 2 byte, B = 48, 84 bit mã hóa, một ký hiệu, 0,144 ms.

### Bài 2 — FFT và lượng tử hóa

Xác định bin 2 kHz và mã hóa các số 4 bit có dấu −8, −1, 0, 7. Với điểm đặc trưng 0,17, tính giá trị lượng tử 4 bit rồi so với ngưỡng 0,17.

**Lời giải.** Bin 20. Các mã bù hai là 1000, 1111, 0000, 0111. Đặc trưng: $\mathrm{round}(15\times0.17)=3$, giải mã bằng 0,2, vẫn yêu cầu kiểm tra. Nếu đầu vào 0,169, làm tròn cũng thành 0,2 nên có thể đảo quyết định ngay cả khi không nhiễu vật lý. Đừng nhầm tái lượng tử hóa dữ liệu ADC có sẵn với việc đo lại bằng cảm biến độ phân giải cao.

### Bài 3 — Nhận ra cải thiện gây hiểu lầm

Tại 8 dB, FNR của raw chỉ khoảng 0,24%. Vì sao hệ thống lại kém so với alarm? Suy ra công thức FNR/FPR khi mất gói độc lập.

**Lời giải.** Gần như mọi gói raw bị loại CRC, kích hoạt kiểm tra, gồm cả mẫu thường (FPR 99,45%). Mẫu lỗi chỉ bị bỏ sót khi đã bị bỏ sót không tính mất gói thêm *và* không bị xóa: $(1-p)FNR_0$. Mẫu thường bị báo kiểm tra khi bị xóa, hoặc không bị xóa nhưng vốn đã bị báo: $p+(1-p)FPR_0$. Vì vậy tổng sai số và tải kiểm tra có thể tăng trong khi FNR giảm.

### Bài 4 — Chi phí và ngưỡng

Với 1.000 bản ghi, trong đó 200 lỗi, 60 FN, 20 FP, 30 gói không dùng được và thời gian phát 0,288 ms, tính chi phí minh họa. Điều gì xảy ra nếu phạt FN tăng từ 10 lên 20? Chỉ dùng dữ liệu huấn luyện để chọn ngưỡng theo chi phí và đề xuất audit độc lập mới.

**Lời giải.** $(10\times60+20+0.25\times30)/1000+0.05\times0.288=0.6419$. Phạt FN 20 làm tăng thêm 0,6, thành 1,2419. Có thể quét lưới ngưỡng theo trung bình $20FN+FP$ trên tập huấn luyện (mã bên dưới), nhưng không dùng tập audit đã dành riêng để chọn. Cần seed audit mới, điều kiện hoạt động xác định trước và giới hạn công bố trước.

```python
import numpy as np
import link_project_original as base
y, _, f = base.source(np.random.default_rng(31), 2000)
s = base.score(f)
grid = np.arange(12, 23)/100
objective = [np.mean(20*(y & (s<t)) + (~y & (s>=t))) for t in grid]
print(grid[np.argmin(objective)])
```

Kết quả 0,12 trên lưới đã cho; ngưỡng này có thể gây kiểm tra quá nhiều. Nhà máy thực cần tính công suất kiểm tra và toàn bộ chi phí chứ không nên áp dụng ngay.

### Bài 5 — Rủi ro ghép cặp và audit

Dùng số đếm audit của alarm, tính chênh lệch sai số điểm. Có thể chấp nhận ứng viên vì rủi ro tổng giảm không?

**Lời giải.** $(165-462)/4096=-0.07251$ (−7,25 đpt). Cận trên đồng thời là −5,18 đpt nhưng cận FNR 39,73% vượt 25%. Quyết định vẫn HOLD. Với 0 quan sát có hại trong $n$ bản ghi iid, cận $U=1-(\alpha')^{1/n}$, không phải 0; cần xét cỡ mẫu và bất định.

### Bài 6 — Thiết kế thí nghiệm thực, không trùng TEX-KNOW

Đề xuất cách đo độ trễ, mất gói và chi phí quyết định trên hệ thống vật lý.

**Lời giải.** Phát lại dạng sóng rung/dòng điện có dấu thời gian và nhãn lỗi đánh giá độc lập qua hai SDR hoặc bệ thử tương đương. Lưu độ dài gói, CRC, dấu thời gian (cần đồng bộ đồng hồ), truyền lại và thời gian xử lý. Ghép cửa sổ giữa các chế độ, đo mất gói và tương quan theo cụm, chia huấn luyện/kiểm định theo thiết bị và ngày đo, đo công suất người kiểm tra và chi phí thật; định trước giới hạn rủi ro trước audit. Nếu bản ghi tương quan, dùng phương pháp bất định phân nhóm hoặc phụ thuộc thời gian thích hợp. Câu hỏi là ảnh hưởng của tầng truyền và độ chính xác ADC/features lên một quy tắc quyết định cố định, không phải truy cập tri thức, truy vấn thích nghi, hệ học kiểm tra textile hay tối ưu chia sẻ thông tin. Mô phỏng này không xác nhận các tuyên bố thực nghiệm đó.

## 8. Giới hạn và cách diễn giải

Chỉ mô phỏng dịch biên độ của một thành phần phổ; bài toán alarm cố ý có cấu trúc ít chiều. Biết kênh hoàn hảo, đồng bộ chính xác, đa đường tĩnh và mất gói iid là giả định lạc quan. Số thứ tự cục bộ theo batch 128, không mô phỏng đảo thứ tự hay giám sát số thứ tự; không có mô hình xác thực/bảo mật. Năng lượng tiêu thụ, độ trễ vô tuyến đo được, gánh nặng tính toán, mất gói theo cụm, drift cảm biến, lỗi đa lớp và tỷ lệ lỗi thực chưa được đo. Lab minh họa đánh đổi DSP/truyền thông và một ví dụ audit thống kê có giới hạn; không phải bằng chứng để thay thế raw bằng alarm trong nhà máy.
