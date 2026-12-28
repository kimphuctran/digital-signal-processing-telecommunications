from pathlib import Path
import subprocess, re
R=Path(__file__).resolve().parents[1]
chapters=[l.split('|') for l in (R/'src/chapters.tsv').read_text().splitlines() if l.strip()]
derivs=[l.split('|') for l in (R/'src/derivations.tsv').read_text().splitlines() if l.strip()]
assert len(chapters)==len(derivs)==18 and all(len(c)==11 for c in chapters) and all(len(d)==2 for d in derivs)
figs=[None,'alias','pcm',None,'step','fft','filter','noise','entropy','capacity','coding','bpsk','constellation','ofdm','mimo','lms','numerology','audit']
def esc(s):
    return s.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('#',r'\#')
parts=[(0,'Signal processing foundations','Nền tảng xử lý tín hiệu'),(8,'Information theory and reliable transmission','Lý thuyết thông tin và truyền tin tin cậy'),(12,'Wireless physical layer','Lớp vật lý vô tuyến'),(16,'2026 research connections','Kết nối nghiên cứu năm 2026')]
for vi in (False,True):
    i=int(vi)
    name='Xu_ly_tin_hieu_so_va_vien_thong' if vi else 'Digital_Signal_Processing_and_Telecommunications'
    title='Xử lý tín hiệu số và ứng dụng trong viễn thông' if vi else r'Digital Signal Processing\\ and Telecommunications'
    sub='Từ lý thuyết thông tin đến AI công nghiệp lấy con người làm trung tâm' if vi else 'From Information Theory to Human-Centered Industrial AI'
    labels=['Mô hình và giả thiết','Suy dẫn','Ví dụ có lời giải','Thực hành tái lập','Bài tập','Lời giải','Tài liệu tham khảo'] if vi else ['Model and assumptions','Derivation','Worked example','Reproducible laboratory','Exercise','Solution','References']
    pre=r'''\documentclass[11pt,oneside,openany]{book}
\usepackage[a4paper,inner=26mm,outer=23mm,top=23mm,bottom=25mm]{geometry}
\usepackage{fontspec}
\setmainfont{DejaVu Serif}
\setsansfont{DejaVu Sans}
\usepackage{amsmath,amssymb,graphicx,xcolor,hyperref}
\definecolor{navy}{HTML}{143B55}
\hypersetup{colorlinks=true,linkcolor=navy,urlcolor=navy}
\pagestyle{plain}
\setlength{\parindent}{0pt}
\setlength{\parskip}{6pt}
\setlength{\emergencystretch}{2em}
\newcommand{\sectiontitle}[1]{\par\medskip{\large\bfseries\color{navy}#1}\par\smallskip}
\begin{document}
\begin{titlepage}
\vspace*{1.5cm}
{\Large\sffamily Kim Phuc Tran}\par\vspace{2cm}
{\color{navy}\rule{\textwidth}{1.2pt}}\par\bigskip
{\Huge\bfseries TITLE}\par\bigskip
{\Large SUBTITLE}\par\vspace{1.2cm}
{\large EDITION}\par\vfill
{\large Phan Chau Trinh University, Vietnam (2009--2012)}\par
{\large ENSAIT -- Université de Lille, GEMTEX (2026)}\par
\vspace{.5cm}
\end{titlepage}
\frontmatter
'''
    history=('Giáo trình được xây dựng trên nền tảng môn học tác giả cho biết đã giảng dạy tại Đại học Phan Châu Trinh từ 2009 đến 2012, phát triển và hoàn thiện trong giai đoạn 2013--2018. Bản hiệu đính năm 2026 hệ thống hóa lại nội dung, cập nhật tài liệu và bổ sung thí nghiệm Python, 5G-Advanced, IMT-2030 và HCLM. Các nội dung hiện đại không được quy về giai đoạn giảng dạy cũ. Không có bản thảo gốc lưu trữ được cung cấp để đối chiếu; cấu trúc chương và ví dụ được biên soạn lại cho bản này.' if vi else 'This textbook builds on the course the author reports teaching at Phan Chau Trinh University from 2009 to 2012 and developing further during 2013--2018. The 2026 revised edition reorganizes the subject and adds Python experiments, updated references, 5G-Advanced, IMT-2030 and HCLM. Modern additions are not attributed to the historical teaching period. No original archived manuscript was supplied for comparison; chapter organization and examples have been newly prepared for this edition.')
    intro=('Đối tượng: sinh viên kỹ thuật điện tử, viễn thông, tự động hóa và khoa học dữ liệu. Kiến thức đầu vào: số phức, giải tích, xác suất cơ bản. Học phần đề xuất 60 giờ: 30 giờ lý thuyết, 12 giờ bài tập, 18 giờ thực hành. Mục tiêu: suy dẫn mô hình, kiểm tra điều kiện áp dụng, thiết kế và đánh giá tuyến truyền dẫn, phân biệt chứng minh với mô phỏng và quyết định triển khai.' if vi else 'Audience: engineering students in electronics, telecommunications, automation and data science. Prerequisites: complex numbers, calculus and basic probability. Suggested 60-hour course: 30 hours lecture, 12 hours tutorial and 18 hours laboratory. Outcomes: derive models, check assumptions, design and evaluate a transmission link, and distinguish proof from simulation and deployment decisions.')
    pre=pre.replace('TITLE',title,1).replace('SUBTITLE',sub).replace('EDITION','Bản hiệu đính 2026 • Giáo trình số' if vi else 'Revised 2026 edition • Digital textbook')
    if vi: pre=pre.replace(r'\begin{document}',r'\renewcommand{\contentsname}{Mục lục}\renewcommand{\chaptername}{Chương}\renewcommand{\partname}{Phần}\begin{document}')
    out=[pre,r'\chapter*{'+('Lời nói đầu' if vi else 'Preface')+'}',esc(history),esc(intro),r'\sectiontitle{'+('Hướng dẫn sử dụng' if vi else 'How to use this book')+'}',esc('Read the model, reproduce each result, change one assumption, and report the resulting failure mode.' if not vi else 'Đọc mô hình, tái lập kết quả, thay đổi một giả thiết và báo cáo cơ chế sai lệch.'),r'\url{https://github.com/kimphuctran/digital-signal-processing-telecommunications}',r'\tableofcontents\mainmatter']
    for n,c in enumerate(chapters):
        for j,en,v in parts:
            if j==n:out.append(r'\part{'+(v if vi else en)+'}')
        out += [r'\chapter{'+esc(c[i])+'}', r'\sectiontitle{'+labels[0]+'}',esc(c[2+i]),r'\begin{equation}'+c[4]+r'\end{equation}',r'\sectiontitle{'+labels[1]+'}',esc(derivs[n][i]),r'\sectiontitle{'+labels[2]+'}',esc(c[5+i])]
        if figs[n]:
            out += [r'\newpage',r'\sectiontitle{'+labels[3]+'}',r'\begin{center}\includegraphics[width=0.94\textwidth]{../figures/'+figs[n]+r'.png}\end{center}',esc('Run labs/run_all.py, inspect the figure, then change a parameter and compare the result with the model. All data are synthetic; use results.json for the reported numeric checks.' if not vi else 'Chạy labs/run_all.py, quan sát hình, sau đó đổi một tham số và đối chiếu kết quả với mô hình. Toàn bộ dữ liệu là mô phỏng; dùng results.json để kiểm tra các giá trị số.')]
        out += [r'\sectiontitle{'+labels[4]+'}',esc(c[7+i]),r'\sectiontitle{'+labels[5]+'}',esc(c[9+i])]
    out += [r'\appendix\chapter{'+('Đồ án tích hợp' if vi else 'Integrated project')+'}',esc('Thiết kế tuyến truyền dữ liệu cảm biến: 16 ksample/s, 12 bit/mẫu, QPSK hoặc 16-QAM, mã khối, kênh AWGN và đa đường. Đo BER, EVM, thông lượng hữu ích và trễ. So sánh phương án gửi mẫu thô, đặc trưng và cảnh báo. Dùng dữ liệu mô phỏng riêng cho thiết kế và kiểm chứng; ghi lỗi mới so với phương án cũ. Báo cáo giả thiết, đồ thị, mã nguồn, hạn chế, cơ chế dự phòng. Thang điểm đề xuất: 25 mô hình, 25 thực nghiệm, 25 đánh giá, 25 tái lập và diễn giải.' if vi else 'Design a sensor link: 16 ksample/s, 12 bits/sample, QPSK or 16-QAM, block coding, AWGN and multipath. Measure BER, EVM, useful throughput and latency. Compare raw samples, features and alarm-only messages. Keep design and validation simulation sets separate; record negative flips relative to the incumbent. Report assumptions, plots, source, limitations and fallback. Suggested rubric: 25 modeling, 25 experiments, 25 evaluation, 25 reproducibility and interpretation.'),
    r'\chapter{'+labels[6]+'}',r'\begin{enumerate}',
    r'\item C. E. Shannon, A Mathematical Theory of Communication, Bell System Technical Journal, 27, 1948.',
    r'\item A. V. Oppenheim and R. W. Schafer, Discrete-Time Signal Processing, 3rd ed., Pearson, 2010.',
    r'\item J. G. Proakis and M. Salehi, Digital Communications, 5th ed., McGraw-Hill, 2008.',
    r'\item T. M. Cover and J. A. Thomas, Elements of Information Theory, 2nd ed., Wiley, 2006.',
    r'\item D. Tse and P. Viswanath, Fundamentals of Wireless Communication, Cambridge University Press, 2005.',
    r'\item Y. Polyanskiy, H. V. Poor and S. Verdú, Channel Coding Rate in the Finite Blocklength Regime, IEEE Transactions on Information Theory, 56(5), 2010.',
    r'\item 3GPP, Releases 18 and 19; TS 38.211 (Physical channels and modulation), release-specific specification. \url{https://portal.3gpp.org/}',
    r'\item ITU-R Recommendation M.2160-0 (2023), Framework and overall objectives of the future development of IMT for 2030 and beyond. \url{https://www.itu.int/rec/R-REC-M.2160/en}',
    r'\item K. P. Tran, Human-Centered Learning Mechanics: Control, Calibration and Governed Action for Industrial AI Decision Systems, Springer Nature, in press (author-reported status).',
    r'\item K. P. Tran, HCLM research repository. \url{https://github.com/kimphuctran/HCLM-CAN-WE-TRUST-THE-NEXT-AI-UPDATE}',
    r'\end{enumerate}\end{document}']
    path=R/'src'/f'{name}.tex';path.write_text('\n\n'.join(out),encoding='utf-8')
    for _ in range(2):
        subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(R/'textbook'),path.name],cwd=path.parent,check=True,stdout=subprocess.DEVNULL)
