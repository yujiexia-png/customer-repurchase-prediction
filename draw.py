from reportlab.pdfgen.canvas import Canvas


def plot(g, path="results/curve.pdf"):
    c = Canvas(str(path),pagesize=(350,228),invariant=1)
    c.setFont("Helvetica",10)
    c.drawString(39,211,"Predicted 30-day repurchase probability")
    for k in range(6):
        y = 37+30*k
        c.setStrokeGray(.85)
        c.line(39,y,335,y)
        c.drawRightString(34,y-3,f"{10*k}%")
    for t in [1,15,30,45,60,75,90]:
        c.drawCentredString(39+296*(t-1)/89,22,str(t))
    c.drawCentredString(186,6,"Days since last purchase")
    for j,name in enumerate(["Logistic","Network"]):
        assert g[name].between(0,.5).all()
        c.setStrokeGray(.35*j)
        c.setLineWidth(1.8)
        c.setDash([5,3] if j else [])
        x = 106+100*j
        c.line(x,198,x+24,198)
        c.drawString(x+29,195,name)
        path = c.beginPath()
        for i,p in enumerate(g[name]):
            (path.moveTo if i==0 else path.lineTo)(39+296*i/89,37+300*p)
        c.drawPath(path)
    c.save()

