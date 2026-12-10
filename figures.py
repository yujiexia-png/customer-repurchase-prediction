"""Vector figures. Optional Poppler preview, independent of the numerical analysis."""
import shutil,subprocess
import pandas as pd
from reportlab.pdfgen.canvas import Canvas
from draw import plot


def render(root):
    main = root/"main"
    plot(pd.read_csv(main/"curve.csv"),main/"curve.pdf")
    s = pd.read_csv(main/"scores.csv")
    c = Canvas(str(main/"monthly.pdf"),pagesize=(350,222),invariant=1)
    c.setFont("Helvetica",10)
    c.drawString(42,207,"Validation Brier score (lower is better)")
    for k in range(6):
        y = 35+28*k
        c.setStrokeGray(.86)
        c.line(42,y,337,y)
        c.drawRightString(37,y-3,f"{.175+.01*k:.3f}")
    for i,m in enumerate(["June","July","August"]):
        c.drawCentredString(55+i*133,16,m)
    for j,name in enumerate(["Constant","Recency","Logistic","Network"]):
        c.setStrokeGray(0)
        c.setDash([[],[2,2],[7,2],[7,2,2,2]][j])
        x = 38+j*79
        c.line(x,190,x+21,190)
        c.drawString(x+24,187,name)
        p = c.beginPath()
        for i,v in enumerate(s[(s.model==name)&(s.month>0)].brier):
            assert .175<=v<=.225
            (p.moveTo if i==0 else p.lineTo)(55+i*133,35+2800*(v-.175))
        c.drawPath(p)
    c.save()
    if shutil.which("pdftoppm"):
        for name in ("curve","monthly"):
            subprocess.run(["pdftoppm","-singlefile","-scale-to","1000","-png",
                            str(main/(name+".pdf")),str(main/name)],check=True)


def held_out_plot(rows, folder):
    """Compare the selected model's mean forecast with observed monthly rates."""
    grouped = rows.groupby("month")[["Network","Logistic","y"]].mean()
    grouped.to_csv(folder/"monthly_rates.csv")
    c = Canvas(str(folder/"monthly_rates.pdf"), pagesize=(350,200), invariant=1)
    c.setFont("Helvetica",10)
    for j,label in enumerate(["Network mean forecast","Observed repurchase"]):
        x = 42+155*j
        c.setFillGray(.72 if j==0 else .12)
        c.rect(x,177,12,10,stroke=0,fill=1)
        c.setFillGray(0)
        c.drawString(x+17,178,label)
    for k in range(6):
        y = 25+27*k
        c.setStrokeGray(.85)
        c.line(36,y,339,y)
        c.drawRightString(31,y-3,f"{10*k}%")
    for i,(month,row) in enumerate(grouped.iterrows()):
        x = 86+100*i
        c.drawCentredString(x,9,{9:"September",10:"October",11:"November"}[month])
        for j,key in enumerate(["Network","y"]):
            p = row[key]
            left = x-34+35*j
            c.setFillGray(.72 if j==0 else .12)
            c.rect(left,25,32,270*p,stroke=0,fill=1)
            c.setFillGray(0)
            c.drawCentredString(left+16,29+270*p,f"{100*p:.1f}%")
    c.save()
