import os
os.makedirs('/home/claude/v2/Onkar-Gupta',exist_ok=True)
R='https://github.com/Onkar-Gupta/'; A='assets/'
RM='(prefers-reduced-motion: reduce)'; M='(max-width: 900px)'
def pic(n,alt,mob=None,still=True,ext='webp',w=None):
    s=[]
    if mob:
        if still: s.append(f'<source media="{M} and {RM}" srcset="{A}{n}-mobile-still.webp">')
        s.append(f'<source media="{M}" srcset="{A}{n}-mobile.{ext}">')
    if still: s.append(f'<source media="{RM}" srcset="{A}{n}-still.webp">')
    s.append(f'<img src="{A}{n}.{ext}"{f" width={chr(34)}{w}{chr(34)}" if w else ""} alt="{alt}">')
    return '<picture>\n    '+'\n    '.join(s)+'\n  </picture>'
def title(n,t): return f'<h3><picture><source media="{M} and (prefers-color-scheme: dark)" srcset="{A}title-{n}-mobile-dark.svg"><source media="{M}" srcset="{A}title-{n}-mobile-light.svg"><source media="(prefers-color-scheme: dark)" srcset="{A}title-{n}-dark.svg"><img src="{A}title-{n}-light.svg" alt="{t}"></picture></h3>\n'
def link(u,p): return f'<a href="{u}">{p}</a>'
svg=lambda n,alt,w=None:f'<img src="{A}{n}.svg"{f" width={chr(34)}{w}{chr(34)}" if w else ""} alt="{alt}">'
btn=lambda n,t:f'<img src="{A}button-{n}.svg" height="36" alt="{t}">'
md=f'''<p align="center">
  {link("https://onkar-gupta.github.io/portfolio/",pic("hero","Onkar Gupta, Computer Vision and AI Engineer. A 3D character of Onkar turns in mid-air while vision models detect him, read his pose and trace his outline.",True,w=836))}
</p>

<p align="center">
  {link("https://onkar-gupta.github.io/portfolio/",btn("portfolio","Portfolio"))}
  {link("https://www.linkedin.com/in/onkar-gupta-ai",btn("linkedin","LinkedIn"))}
  {link("mailto:onkar.gupta.ai@gmail.com",btn("email","Email"))}
</p>

{title("about","About me")}
I'm Onkar, a computer vision and AI engineer with an MSc in Applied AI from WMG, University of Warwick. I build systems that see, then test them against rules I write down before any results exist. When a model misses the mark, I publish that too.

Before my MSc I was a Computer Vision Intern at Adani AI Labs, working with drone video, thermal images and airport retail data. Since then I have released five open-source projects, each with tests and honest numbers.

**Open to work:** Computer Vision, Machine Learning and Applied AI Engineer roles in the UK, Europe and the UAE.

{title("work","Selected work")}
<p align="center">
  {link(R+"ppe-compliance-detection",pic("ppe","PPE compliance detection, MSc dissertation. 18 training runs: the training data mattered far more than the choice of YOLO version.",True,w=836))}
  {link(R+"object-tracking-counter",pic("tracker","Object tracking counter: 19 frames a second on a laptop CPU, checked against 146 true crossings.",w=416))}
  {link(R+"rag-secure-retrieval",svg("rag","Secure document Q&amp;A: 0 forbidden passages retrieved in 480 test runs, down from 240.",416))}
  {link(R+"sponsor-scout",svg("scout","Sponsor Scout: 0.99 field accuracy after fine-tuning, up from 0.74, on 50 synthetic adverts.",416))}
  {link(R+"recommendation-engine",pic("recommender","Recommendation engine: NDCG@10 of 0.296 on MovieLens, against 0.225 for the SVD baseline.",w=416))}
</p>

**Try them:** [PPE detection](https://onkar-gupta.github.io/ppe-compliance-detection/) · [Tracking counter](https://huggingface.co/spaces/Onkar-Gupta-HF/track-counter) · [Secure Q&A](https://onkar-gupta.github.io/rag-secure-retrieval/) · [Sponsor Scout](https://onkar-gupta.github.io/sponsor-scout/) · [Recommendation engine](https://huggingface.co/spaces/Onkar-Gupta-HF/recommendation-engine)

{title("experience","Experience")}
**Computer Vision Intern, Adani AI Labs** (Nov 2024 to May 2025)<br>
Built a model that flags suspicious transactions at airport shops, and object detection for drone video that combines normal and thermal cameras.

**Data Science Intern, Ardent Computech** (Jun 2023 to Jan 2024)<br>
Compared three machine learning models for predicting heart failure on a public clinical dataset.

**MSc Applied Artificial Intelligence, WMG, University of Warwick** (2025 to 2026)<br>
**B.Tech Computer Science (Data Science), The Heritage Institute of Technology** (2021 to 2025)

{title("toolkit","Toolkit")}
<p align="center">
  <picture>
    <source media="{M}" srcset="{A}toolkit-mobile.svg">
    {svg("toolkit","Computer vision: object detection, YOLO, PyTorch, OpenCV, thermal imaging, ONNX Runtime, model evaluation. ML and LLMs: TensorFlow, scikit-learn, LoRA and QLoRA, RAG, Chroma, Ollama. Engineering: Python, FastAPI, Docker, GitHub Actions, pytest, Git.",836)}
  </picture>
</p>

<p align="center">
  {link("mailto:onkar.gupta.ai@gmail.com",pic("footer","Let's build something that works. onkar.gupta.ai@gmail.com",True,w=836))}
</p>

<p align="center"><sub>The boxes, scores and pose points in the top film are real output from YOLOX and MediaPipe, lightly smoothed. YOLOX says "person"; "engineer" is my edit. Project footage: Mixkit and Pexels.</sub></p>
'''
i=md.index('PPE compliance detection, MSc');i=md.rindex('<p align',0,i);j=md.index('**Try them');md=md[:i]+md[i:j].replace('<img ','<img vspace="3" ')+md[j:]
open('/home/claude/v2/Onkar-Gupta/README.md','w').write(md)
