"""Build both public monographs. See README for the unmodified SNmono class."""
from pathlib import Path
import subprocess, sys
R=Path(__file__).resolve().parents[1]
S=R/'src'
chapters=[l.split('|') for l in (S/'chapters.tsv').read_text(encoding='utf-8').splitlines() if l.strip()]
derivs=[l.split('|') for l in (S/'derivations.tsv').read_text(encoding='utf-8').splitlines() if l.strip()]
captions={x[0]:x[1:] for x in (l.split('|') for l in (S/'captions.tsv').read_text(encoding='utf-8').splitlines())}
assert len(chapters)==len(derivs)==18 and all(len(c)==11 for c in chapters) and all(len(d)==2 for d in derivs)
figs=[None,'alias','pcm',None,'step','fft','filter','noise','entropy','capacity','coding','bpsk','constellation','ofdm','mimo','lms','numerology','audit']
def esc(s):
    return s.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('#',r'\#')
def prose(s):
    return '$'.join(t if i%2 else esc(t) for i,t in enumerate(s.split('$')))
parts={1:('Discrete signals and systems','Tín hiệu và hệ rời rạc'),9:('Information and transmission','Thông tin và truyền dẫn'),13:('Receivers and radio links','Máy thu và tuyến vô tuyến'),17:('Wireless networks and edge inference','Mạng vô tuyến và suy luận tại biên'),19:('Fourier learning and human-centered AI','Học với Fourier và AI lấy con người làm trung tâm')}
plans={int(x[0]):x for x in (l.split('|') for l in (S/'parts.tsv').read_text(encoding='utf-8').splitlines())}
def build(lang):
    i=int(lang=='vi')
    def tr(en,vi):return (en,vi)[i]
    name=tr('Digital_Signal_Processing_and_Telecommunications','Xu_ly_tin_hieu_so_va_vien_thong')
    title=tr('Digital Signal Processing and Telecommunications','Xử lý tín hiệu số và ứng dụng trong viễn thông')
    subtitle=tr('From information theory to Fourier Transformers and human-centered AI','Từ lý thuyết thông tin đến Transformer kết hợp Fourier và AI lấy con người làm trung tâm')
    year=tr("Author’s digital teaching edition, December 2026","Giáo trình điện tử của tác giả, tháng 12 năm 2026")
    dates=tr(r'2009--2012\quad Teaching\\2013--2018\quad Writing and completion\\2026\quad Revision, new references and publication',r'2009--2012\quad Giảng dạy học phần\\2013--2018\quad Biên soạn và hoàn thiện\\2026\quad Hiệu đính, cập nhật tài liệu và công bố')
    out=[r'\input{monograph}',r'\hypersetup{pdftitle={'+title+r'},pdfauthor={Kim Phuc Tran},pdfsubject={'+subtitle+r'},pdflang={'+lang+'}}']
    if i:out.append(r'\renewcommand{\contentsname}{Mục lục}\renewcommand{\chaptername}{Chương}\renewcommand{\figurename}{Hình}\renewcommand{\tablename}{Bảng}\renewcommand{\partname}{Phần}\renewcommand{\appendixname}{Phụ lục}\renewcommand{\bibname}{Tài liệu tham khảo}\renewcommand{\refname}{Tài liệu tham khảo}')
    out.extend([r'\begin{document}',r'\lefthyphenmin=2\relax\righthyphenmin=3\relax',r'\hypersetup{pageanchor=false}',r'\author{Kim Phuc Tran}',r'\title{\color{sea}'+title+'}',r'\subtitle{'+subtitle+'}',r'\date{'+year+r'\\[1.2em]\normalsize '+dates+r'\coverplot}',r'\maketitle',r'\frontmatter\setcounter{page}{2}',r'\hypersetup{pageanchor=true}',r'\input{preface.'+lang+'}',r'\tableofcontents',r'\mainmatter'])
    for n in range(1,25):
        if n in parts:
            par=plans[n]
            data=[parts[n][i],par[1+i],par[3+i],tr('Before moving on','Trước khi chuyển phần'),par[5+i],*par[7:]]
            out.append(r'\studyplan{'+ '}{'.join(data)+'}')
        inp=r'\input{extensions/ch%02d.%s}'%(n,lang)
        if n>18:
            out.append(inp)
            continue
        c=chapters[n-1]
        f=figs[n-1]
        out.extend([r'\chapter{'+esc(c[i])+'}',prose(c[2+i]),r'\begin{equation}'+c[4]+r'\end{equation}',prose(derivs[n-1][i]),r'\paragraph{'+tr('Worked example.','Ví dụ có lời giải.')+'} '+prose(c[5+i]),inp])
        if n in (10,15):out.append(r'\clearpage')
        if f:out.append(r'\plotd{'+f+'}{'+esc(captions[f][i])+'}')
        out.append(r'\par\medskip\noindent\begin{minipage}{\linewidth}\textbf{'+tr('Check your reasoning.','Tự kiểm tra.')+'} '+prose(c[7+i])+r'\par\smallskip\noindent\textbf{'+tr('Answer.','Đáp án.')+'} '+prose(c[9+i])+r'\end{minipage}')
    out.extend([r'\appendix',r'\input{extensions/project.'+lang+'}',r'\input{guide.'+lang+'}',r'\backmatter',r'\input{references}',r'\end{document}'])
    tex=S/(name+'.tex')
    tex.write_text('\n\n'.join(out)+'\n',encoding='utf-8')
    if '--source-only' in sys.argv:return
    output=R/'textbook'
    output.mkdir(exist_ok=True)
    for k in range(3):
        with (output/(lang+'-pass.log')).open('wb') as log:
            subprocess.run(['xelatex','-interaction=nonstopmode','-halt-on-error','-output-directory='+str(output),tex.name],cwd=S,stdout=log,check=True)
    print(output/(name+'.pdf'))
if __name__=='__main__':
    for lang in ('en','vi'):
        if not {'en','vi'}.intersection(sys.argv) or lang in sys.argv:build(lang)
