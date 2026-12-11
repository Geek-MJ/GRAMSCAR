"""Build the three required TD3 slides (python-pptx)."""
import csv
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
HERE=Path(__file__).resolve().parent
def read(n):
    return list(csv.DictReader((HERE/n).open(newline="",encoding="utf-8")))
prs=Presentation(); prs.slide_width=Inches(16); prs.slide_height=Inches(9)
BG="F5F7FA"; INK="162A3C"; MUT="516578"; TEAL="087C83"; GREEN="D9F0E7"; RED="F9DCD7"; AMBER="FBE8C3"; WHITE="FFFFFF"; DARK="1A4153"; LINE="D7E1E9"
def rgb(s): return RGBColor.from_string(s)
def box(s,x,y,w,h,fill,stroke=None):
    sh=s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x),Inches(y),Inches(w),Inches(h));sh.fill.solid();sh.fill.fore_color.rgb=rgb(fill)
    if stroke:sh.line.color.rgb=rgb(stroke)
    else:sh.line.fill.background()
    return sh
def txt(s,x,y,w,h,t,size=18,bold=False,color=INK,align=PP_ALIGN.LEFT):
    sh=s.shapes.add_textbox(Inches(x),Inches(y),Inches(w),Inches(h))
    tf=sh.text_frame;tf.clear();tf.word_wrap=True;tf.margin_left=Inches(.04);tf.margin_right=Inches(.04);tf.margin_top=Inches(.015);tf.margin_bottom=Inches(.015)
    tf.vertical_anchor=MSO_ANCHOR.MIDDLE
    for i,line in enumerate(t.split("\n")):
        p=tf.paragraphs[0] if i==0 else tf.add_paragraph();p.text=line;p.alignment=align
        p.font.name="Aptos";p.font.size=Pt(size);p.font.bold=bold;p.font.color.rgb=rgb(color);p.space_after=Pt(2)
    return sh
def head(n,title,sub):
    s=prs.slides.add_slide(prs.slide_layouts[6]);s.background.fill.solid();s.background.fill.fore_color.rgb=rgb(BG)
    box(s,0,0,16,.12,TEAL);txt(s,.55,.3,14,.62,title,32,True)
    txt(s,.58,.98,14.7,.35,sub,15,False,MUT)
    box(s,.55,8.48,14.9,.015,LINE);txt(s,.55,8.58,13,.25,"GRAMSCAR  /  DIA2_3  /  TD3  •  11 DEC 2026  •  Fixed batch of 20 questions",11,False,MUT);txt(s,14.55,8.55,.9,.28,f"{n} / 3",12,True,TEAL,PP_ALIGN.RIGHT)
    return s
matrix=read("model-question-matrix.csv")
models=list(matrix[0])[3:]; names=["20B","120B","Cohere","Qwen","Dots","Ling"]
s=head(1,"Six models, one benchmark","TD1 real traces + Ling day-model replay  |  Same C01–C20 reference values; latest usable attempt per model")
# matrix rows 20 plus headings
x=.58;y=1.60;rh=.265; widths=[.72,.8]+[1.05]*6
headers=["Case","Family"]+names
xx=x
for h,w in zip(headers,widths):
    box(s,xx,y,w-.025,.34,DARK);txt(s,xx,y,w-.025,.34,h,11,True,WHITE,PP_ALIGN.CENTER);xx+=w
for i,r in enumerate(matrix):
    yy=y+.36+i*rh;xx=x
    vals=[r["case_id"],r["family"].replace("combinations","Combo")]+[r[m] for m in models]
    for j,(v,w) in enumerate(zip(vals,widths)):
        fill=WHITE if j<2 else GREEN if v.endswith(" OK") else RED if v.endswith(" WRONG") else AMBER
        val=v if j<2 else ("OK" if v.endswith(" OK") else "ERR" if v.endswith(" WRONG") else "—")
        box(s,xx,yy,w-.025,rh-.015,fill);txt(s,xx,yy,w-.025,rh-.015,val,10,j>=2,INK,PP_ALIGN.CENTER);xx+=w
yy=y+.36+20*rh
xx=x
for v,w in zip(["Correct","/20"]+[str(sum(r[m].endswith(" OK") for r in matrix)) for m in models],widths):
    box(s,xx,yy,w-.025,.34,DARK);txt(s,xx,yy,w-.025,.34,v,11,True,WHITE,PP_ALIGN.CENTER);xx+=w
txt(s,.6,7.77,8.1,.35,"OK = correct     ERR = wrong value     — = no answer",12,False,MUT)
# right panel
box(s,8.8,1.60,6.65,6.49,WHITE,LINE)
txt(s,9.05,1.82,6.05,.42,"Dated paid routes  •  USD / million tokens",18,True,TEAL)
prices=[("20B","0.17 / 0.36"),("120B","0.33 / 0.71"),("Qwen","0.80 / 4.00"),("Cohere, Dots, Ling","N/A (no exact paid price)")]
for i,(a,b) in enumerate(prices):
    yy=2.37+i*.44
    txt(s,9.12,yy,2.1,.34,a,14,True);txt(s,11.22,yy,3.98,.34,b,14,False)
txt(s,9.12,4.2,6,.35,"Prices: 02 Dec 2026; input / output. N/A ≠ zero.",12,False,MUT)
box(s,9.05,4.75,6.1,.018,LINE)
txt(s,9.05,4.9,6.05,.4,"Where the models fail",18,True,TEAL)
txt(s,9.05,5.45,6.02,1.35,"• Age boundaries, extra date filters and combined conditions.\n• Ling C18 checks the exact birthday; C19 selects one birth date.\n• Dots C17: invalid SQL, no usable result.",15)
txt(s,9.05,7.15,6,.68,"122 trace rows = 102 real + 20 replay. Two Qwen 429 retries are calls, not extra votes.",13,False,MUT)
# slide 2
s=head(2,"A majority is not a correctness check","Fixed panels, one ballot per model, no reference read during the vote")
rows=read("part-b-decisions.csv")
quorums=[("TD2 2-of-3","quorum_td2_2_of_3"),("Day 2-of-3","quorum_day_2_of_3"),("TD2 3-of-5","quorum_td2_3_of_5_optional")]
x=.62; y=1.65; labelw=2.25; cw=.54
for j in range(20):
    txt(s,x+labelw+j*cw,y,.59,.32,f"{j+1:02}",11,True,MUT,PP_ALIGN.CENTER)
for i,(label,key) in enumerate(quorums):
    yy=y+.43+i*.67;txt(s,x,yy,labelw-.1,.57,label,16,True)
    data={r["case_id"]:r for r in rows if r["configuration"]==key}
    for j in range(20):
        outcome=data[f"C{j+1:02}"]["outcome"]; fill={"correct":GREEN,"incorrect":RED,"abstentions":AMBER}[outcome]
        box(s,x+labelw+j*cw,yy,cw-.035,.57,fill);txt(s,x+labelw+j*cw,yy,cw-.035,.57,{"correct":"OK","incorrect":"ERR","abstentions":"—"}[outcome],11,True,INK,PP_ALIGN.CENTER)
    counts=[sum(v["outcome"]==k for v in data.values()) for k in ("correct","incorrect","abstentions")]
    txt(s,13.98,yy,1.33,.57,"/".join(map(str,counts)),15,True,INK,PP_ALIGN.RIGHT)
txt(s,13.82,1.62,1.5,.32,"Right / wrong / no",9,False,MUT,PP_ALIGN.RIGHT)
# two examples
for xx,title,big,body in [
    (.62,"C02  •  Old five-model panel","0 ≠ 590,320 cents","20B + Cohere + Dots agree on zero.\nFixed TD2 panel and day panel return the correct value."),
    (8.15,"C19  •  New day panel","0 ≠ 1,990 cents","120B + Ling agree on zero; 20B is correct.\nFixed TD2 panel abstains; the new panel accepts the error.")]:
    box(s,xx,4.18,7.23,2.65,WHITE,LINE);txt(s,xx+.25,4.4,6.73,.46,title,19,True,TEAL);txt(s,xx+.25,4.96,6.73,.52,big,25,True,INK);txt(s,xx+.25,5.62,6.73,.94,body,16)
box(s,.62,7.12,14.76,.86,DARK);txt(s,.86,7.22,14.26,.62,"Check: recompute completed age and date/product filters using independent SQL against the source before delivering customer figures.",18,True,WHITE)
# slide 3
s=head(3,"Recommendation: TD2 routing + independent SQL check","Customer-facing revenue figure  |  Illustrative loss assumptions: USD 200/error and USD 2/abstention")
box(s,.6,1.56,8.4,4.08,WHITE,LINE)
txt(s,.84,1.76,7.93,.44,"Observed baseline  •  total cost per question",20,True,TEAL)
hdrs=[("Configuration",.86,2.75),("API-equiv. total",3.7,2.85),("Actual spend¹",6.53,2.19)]
for a,xx,w in hdrs:txt(s,xx,2.34,w,.36,a,13,True,MUT)
for i,(label,api,native) in enumerate([("20B alone","$20.000198001","N/A"),("120B alone","$10.0003946465","N/A"),("TD2 routing","$0.0002494215","N/A")]):
    yy=2.85+i*.62
    box(s,.84,yy,7.92,.52,GREEN if i==2 else BG)
    txt(s,.93,yy,2.72,.52,label,16,i==2);txt(s,3.7,yy,2.85,.52,api,16,True);txt(s,6.53,yy,2.19,.52,native,15,False)
txt(s,.88,4.88,7.85,.53,"20/20 right  •  0/20 wrong  •  0/20 abstentions (routing)",16,True)
box(s,9.23,1.56,6.16,4.08,DARK)
txt(s,9.48,1.79,5.66,.44,"Tipping point & uncertainty",20,True,WHITE)
txt(s,9.49,2.37,5.6,.59,"$0.000514205 / error",26,True,WHITE)
txt(s,9.49,3.04,5.6,.42,"Above this, routing beats 20B at observed rates.",13,False,WHITE)
txt(s,9.49,3.6,5.6,.55,"95% Wilson: 0%–16.1%",22,True,WHITE)
txt(s,9.49,4.19,5.6,1.14,"Stressed total: $32.22627452/question.\nObserved winner is not robust under this asymmetric stress.",14,False,WHITE)
box(s,.6,5.88,14.79,1.39,WHITE,LINE)
txt(s,.83,6.02,14.3,.39,"Withdrawal scenario  •  Qwen fallback for four F2 cases",19,True,TEAL)
txt(s,.83,6.51,14.2,.5,"20/20 right, 0/20 wrong, 0/20 abstain  |  24 attempts, 4 refusals  |  $0.000348143/question  |  +$0.0000987215/question",15,True)
txt(s,.64,7.43,14.7,.84,"¹ Actual spend is unavailable for successful Groq calls. API equivalents exclude verification cost. Routing was selected on this same non-random batch; Ling is replayed, the withdrawal is simulated, and reference SQL exists only on the test bench.",13,False,MUT)
prs.save(HERE/"slides.pptx")
print("Created",HERE/"slides.pptx",len(prs.slides),"slides")
