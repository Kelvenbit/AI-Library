from pathlib import Path
import json, os
from html import escape as e
from urllib.parse import urlsplit,quote
os.chdir(Path(__file__).resolve().parent)
def url(s):
    if urlsplit(s).scheme not in ('http','https'): raise ValueError(s)
    return e(s)
def page(title,body,root=''):
    return f"""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{title} · AI 资料库</title><link rel="stylesheet" href="{root}style.css"><body id="top"><header><a href="{root}index.html">◩　AI 资料库</a><small>FIELD NOTES　/　实践笔记</small></header><main>{body}</main><footer>原图版权归原作者所有<a href="#top">回到顶部 ↑</a></footer></body></html>"""
cards=[];cats=set();seen=set();links=[]
files=sorted(Path('library').glob('*/*/post.json'),key=lambda f:json.loads(f.read_text())['saved'],reverse=True)
for f in files:
    d=json.loads(f.read_text())
    if d['url'] in seen: raise ValueError('重复来源')
    seen.add(d['url'])
    cat=e(f.parent.parent.name);cats.add(cat)
    title,author,source,date,summary,reason,practice,saved=[e(d[k]) for k in ('title','author','source','published','summary','reason','practice','saved')]
    score=int(d['score'])
    tags='　'.join('#'+e(x) for x in d['tags'])
    path=quote(str(f.parent/'index.html'))
    meta=f'{source} · {author}　{date}'
    groups={}
    for i,item in enumerate(d['items'],1):
        name=e(item['title']);pic=''
        if item.get('image'):
            file=f.parent/item['image']
            if not file.is_file() or not file.resolve().is_relative_to(f.parent.resolve()):raise ValueError(file)
            src=quote(item['image'])
            pic=f'<div><a href="{src}"><img loading="lazy" src="{src}" alt="{name}原图"></a><small><a href="{url(item["original"])}">来源图片 ↗</a></small></div>'
        groups.setdefault(e(item['group']),[]).append(f'<article class="{"" if pic else "plain"}">{pic}<div><em>№ {i:02}</em><h3>{name}</h3><p>{e(item["note"])}</p></div></article>')
    nav=''.join(f'<a href="#g{i}">{g} · {len(rows)}</a>' for i,(g,rows) in enumerate(groups.items()))
    body=''.join(f'<h2 id="g{i}">{g}</h2>'+''.join(rows) for i,(g,rows) in enumerate(groups.items()))
    (f.parent/'index.html').write_text(page(title,f"""
    <div class="line"><strong>{cat}　/　{date}</strong><a href="{url(d['url'])}">查看原帖 ↗</a></div>
    <h1>{title}</h1><p>{summary}</p><small>{source}　<a href="{url(d['profile'])}">{author}</a>　{tags}</small>
    <aside><b>收录评价　{score} / 10</b><p>{reason}</p><b>建议先试</b><p>{practice}</p></aside>
    <nav>{nav}</nav>{body}<details><summary>原文与来源记录</summary><pre>{e(d.get('text',''))}</pre>
    <small>收录于 {saved}　<a href="post.json">完整元数据</a></small></details>""",'../../../'))
    cards.append(f'<section data-cat="{cat}"><a href="{path}"><div class="line"><strong>{cat}</strong><em>{score} / 10</em></div><h2>{title} ↗</h2><p>{summary}</p><small>{meta}　{tags}</small></a></section>')
    links.append(f"- [{title}](https://kelvenbit.github.io/AI-Library/{path}) · {cat} · {score}/10 · [{author} 原帖]({d['url']})")
opts=''.join(f'<option>{c}</option>' for c in sorted(cats))
Path('index.html').write_text(page('目录',f"""<strong>收藏 / {len(cards):02}　　主题 / {len(cats):02}</strong><h1>AI 资料库</h1>
<nav><input type="search" aria-label="搜索" placeholder="搜索标题、作者、标签或摘要"><select aria-label="分类"><option value="">全部主题</option>{opts}</select></nav>
<h2>最近收录</h2>{''.join(cards)}<p hidden id="empty">没有匹配的资料，试试其他关键词。</p>
<script>
const q=document.querySelector('input'),c=document.querySelector('select');
q.oninput=c.onchange=()=>{{
let n=0;for(const s of document.querySelectorAll('section')){{
s.hidden=!!((c.value&&s.dataset.cat!==c.value)||!s.textContent.toLowerCase().includes(q.value.trim().toLowerCase()));if(!s.hidden)n++
}}document.querySelector('#empty').hidden=n>0}}
</script>"""))
Path('README.md').write_text('# AI 资料库\n\n[在线阅读资料库](https://kelvenbit.github.io/AI-Library/)\n\n下载或克隆后双击 index.html 离线阅读。GitHub 文件页显示 HTML 源码。\n\n'+'\n'.join(links)+'\n\n收录分数综合可操作性、证据质量、信息增量和 AI 相关性。配图归原作者所有。维护方式见 [AGENTS.md](AGENTS.md)。\n')
