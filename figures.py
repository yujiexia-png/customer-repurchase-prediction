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
