from pathlib import Path
from lxml import html
import base64,zipfile,io
root=Path(__file__).resolve().parent
out=root.parent/'面罩_M_V3'
css=(root/'guide.css').read_text('utf8')
guide="""<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>面罩与背饰 V3 ｜ 试戴、装配和接管</title>
<style>@styles@
header article{padding-right:14px}header nav a{font-size:14px} figure{background:#202431}
figure img{object-fit:contain}article p{line-height:1.72}
</style></head><body><main>
<header><article><small>成人中号　·　V3</small><h1>面罩与背饰</h1>
<p>三角浅刻在内凹面板上。两侧圆盘的中心比 V2 高 18 mm，盘盖与底座之间留有透气缝。</p>
<dl><div><dt>面罩总宽</dt><dd>158.3 mm</dd></div><div><dt>面罩壳高</dt><dd>105 mm</dd></div><div><dt>含螺旋总高</dt><dd>159.1 mm</dd></div></dl>
<nav><a href="#fit">先试戴</a><a href="#print">打印文件</a><a href="#mask">装面罩</a><a href="#back">接背管</a></nav></article>
<img src="@main@" alt="V3 佩戴版面罩"></header>
<section id="fit"><figure><img src="@fit@" alt="贴脸试戴框、扁带与软管量规、10 mm 接头"></figure>
<article><h2>先穿带试戴</h2>
<p>用 <a href="00_试戴框和试装件.3mf">试戴框和试装件</a> 按 100% 打印。试戴框取自面罩的贴脸边缘，保留两侧带孔。清除支撑、打磨边缘后再试，先检查鼻梁、脸颊和下巴的接触位置，然后试贴软垫。</p>
<p>量规长孔 21.5 × 3.5 mm 对应 20 mm 松紧带，短孔 13 × 3 mm 对应顶部挂耳。小圆孔 Ø13.1 mm 试插面罩接头短粗端，大圆孔 Ø17 mm 试穿软管。建议主软管内径 10 mm、外径 14–16 mm。</p>
<p>试戴框用于检查轮廓，装上圆盘后的视野和鼻尖间隙请再用完整面罩确认。若要改脸部尺寸，挂带孔、圆盘贴合面和管接口要单独保留原尺寸。</p>
</article></section>
<section id="print"><article><h2>在 Bambu Studio 打开工程</h2>
<p><a href="01_V3_面罩三色_H2C.3mf">面罩三色工程</a> 共 5 件，<a href="02_V3_背饰与分流三色_H2C.3mf">背饰三色工程</a> 共 4 件。分别打开项目。预设为 H2C、0.2 mm 喷嘴、0.10 mm 层高和 PLA。按白色、玫红、深紫的顺序核对耗材，换线材时按实际颜色重算冲刷量。</p>
<p>也可用 <a href="03_面罩单色.3mf">面罩单色</a>、<a href="04_背饰与分流单色.3mf">背饰单色</a> 或 <a href="STL/">独立 STL</a>。通用模型以毫米计，请自行选择机器和支撑。用 STL 打印时，02 号圆盘盖需两件。</p>
<p>主体开口向下，盘盖图案向上，背饰平背贴板。检查鼻梁内侧、圆盘座、螺旋和 Y 形管嘴下方的支撑，预览中检查管道内的支撑是否能拆出。两个三色工程均已在本机核对导入与摆盘，实际切片和试打待确认。</p>
</article><figure><img src="@rear@" alt="面罩的贴脸轮廓、后孔和圆座"></figure></section>
<section id="mask"><figure><img src="@exp@" alt="面罩五件分解图"></figure><article>
<h2>装配面罩</h2><ol>
<li>先干装两个圆盘盖，靶心朝外。对准底座上环列的六个平面支点，只在支点上点胶，留出周围通风缝。</li>
<li>将 10 mm 面罩接头的短粗端插入下巴底孔，带凸环的一端朝下。贴合后固定，待胶完全固化。</li>
<li>把三圈镂空螺旋的上环粘到接头凸台，保持同心。螺旋净孔 17 mm，长 51 mm。先托住每一圈拆净支撑，再把玫红软管从底端穿入并套紧接头。</li>
<li>8 mm、12 mm 备选接头仅配面罩，使用前要检查软管外径能否通过螺旋。背饰和 Y 形件按下方管径接管。</li>
</ol></article></section>
<section><article><h2>穿带位置</h2>
<p>松紧带从脑后绕到两侧，从外侧穿过圆盘后方竖孔，绕过面罩后缘向后折回。用调节扣或缝线固定，逐渐调紧。顶部小扁口供细带和轻量挂件使用。</p>
<p>松紧带、调节扣、佩戴软垫、胶和各段软管需另备。用在衣领处时可通过上方挂耳固定。</p>
<p><a href="面罩侧视.png">查看带软管的侧视图</a></p>
</article><figure><img src="@strap@" alt="20 mm 头带从侧后方竖孔穿过"></figure></section>
<section id="back"><figure><img src="@hose@" alt="背饰左下细管独立，正下主软管接白色 Y 形分流件"></figure><article>
<h2>背饰与一分二接管</h2>
<p>白色外圈直径约 119.2 mm，连下方尖形护罩高 143.6 mm。背饰周围有四对缝孔，可用线缝在服装上。先试放，再按穿着位置决定每段软管长度。</p>
<ol><li>背面朝衣服，单根深色辐条朝正上方。把 06 号粗接头的直柱粘入尖形护罩底部，07 号细接头粘入左下方小孔，两处凸环都朝外。</li>
<li><b>正下主线</b>　用内径 10 mm 软管连接粗接头和白色 Y 形件上口。按示意间距，先预留约 140 mm 管长，试装后再修剪，两端各要套入约 16 mm。</li>
<li><b>两侧分支</b>　Y 形件的两个斜口分别连接一根内径 10 mm 软管，沿衣服左右铺开。三个接口内部相通，通道直径 6.4 mm。</li>
<li><b>左下细线</b>　小接头按内径 6 mm 的软管设计，用一根细管单独沿左侧走线。两根线在图中交叉处各自独立。背饰上的两处接头是独立装饰管座。</li></ol>
<p><a href="STL/08_白色Y形一分二_10mm.stl">单独打开白色 Y 形件 STL</a></p>
</article></section>
<aside>仅作 Cosplay 服饰道具。保留面罩周围的通风空间，装饰软管远离供气设备。佩戴有不适时立即取下。</aside>
<footer>V3 按成人中号和参考图估算。图中硬质部件由打印网格渲染，软管与松紧带用于说明连接位置。</footer>
</main></body></html>"""
guide=guide.replace('@styles@',css)
for key,file in [('main',out/'面罩装配预览.png'),('fit',root/'fit.png'),('rear',root/'back.png'),('exp',root/'exp.png'),('strap',out/'穿带示意.png'),('hose',out/'背饰接管示意.png')]:
    data=base64.b64encode(file.read_bytes()).decode()
    guide=guide.replace('@'+key+'@','data:image/png;base64,'+data)
doc=html.fromstring(guide)
for link in doc.xpath('//a/@href'):
    assert link[1:] in doc.xpath('//@id') if link.startswith('#') else (out/link).exists()
(out/'试戴与装配.html').write_text(guide,encoding='utf8')
pack=out.parent/'面罩与背饰_V3_打印包.zip'
with zipfile.ZipFile(pack,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
    for path in sorted(out.rglob('*')):
        if path.is_file():z.write(path,path.relative_to(out.parent))
with zipfile.ZipFile(pack) as z:
    assert z.testzip() is None
    for name in z.namelist():
        assert z.read(name)==(out.parent/name).read_bytes()
        if name.endswith('.3mf'): assert zipfile.ZipFile(io.BytesIO(z.read(name))).testzip() is None
    print(*z.namelist(),sep='\n')
    print(len(z.namelist()),pack.stat().st_size)
