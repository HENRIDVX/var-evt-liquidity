Function Regress(x() As Double, y() As Double, n As Long, r2 As Double) As Double
    Dim i As Long, mx As Double, my As Double, sxy As Double, sxx As Double
    Dim a As Double, b As Double, sres As Double, stot As Double
    For i = 1 To n
        mx = mx + x(i) / n
        my = my + y(i) / n
    Next i
    For i = 1 To n
        sxy = sxy + (x(i) - mx) * (y(i) - my)
        sxx = sxx + (x(i) - mx) ^ 2
    Next i
    a = sxy / sxx
    b = my - a * mx
    For i = 1 To n
        sres = sres + (y(i) - a * x(i) - b) ^ 2
        stot = stot + (y(i) - my) ^ 2
    Next i
    r2 = 1 - sres / stot
    Regress = a
End Function


Function Impact(ws As Worksheet, last As Long, lag As Long, p As Double, r2 As Double) As Double
    Dim x() As Double, y() As Double, n As Long, i As Long
    ReDim x(1 To last)
    ReDim y(1 To last)
    For i = 2 To last - lag
        If ws.Cells(i, 3).Value <> "" Then
            n = n + 1
            x(n) = ws.Cells(i, 4).Value * ws.Cells(i, 3).Value ^ p
            y(n) = ws.Cells(i + lag, 5).Value - ws.Cells(i, 5).Value
        End If
    Next i
    Impact = Regress(x, y, n, r2)
End Function


Sub QuestionD()
    Dim ws As Worksheet, res As Worksheet
    Dim last As Long, i As Long, h As Long, k As Long, j As Long
    Dim xi As Double, sigma As Double, imp As Double, gam As Double, eta As Double, etah As Double
    Dim r2lin As Double, r2perm As Double, r2sqrt As Double, sq As Double
    Dim lam As Double, c As Double, kap As Double, m As Double, s As Double
    Dim hp(0 To 24) As Double, ch(1 To 24) As Double
    Dim xs As Variant, xt As Double, hold(0 To 24) As Double, sales(1 To 24) As Double
    Dim sn2 As Double, sx2 As Double, el As Double, sd As Double

    Set ws = ThisWorkbook.Sheets("Ex 2")
    last = ws.Cells(ws.Rows.Count, 1).End(xlUp).Row

    For i = 2 To last
        xi = xi + ws.Cells(i, 2).Value
    Next i
    xi = xi / (last - 1) / 2

    hp(0) = ws.Cells(2, 5).Value
    For h = 1 To 24
        hp(h) = ws.Cells(2, 5).Value
        For i = 2 To last
            If ws.Cells(i, 1).Value < h / 24 Then hp(h) = ws.Cells(i, 5).Value
        Next i
    Next h
    For h = 1 To 24
        ch(h) = hp(h) - hp(h - 1)
        m = m + ch(h) / 24
    Next h
    For h = 1 To 24
        s = s + (ch(h) - m) ^ 2
    Next h
    sigma = Sqr(s / 23)

    imp = Impact(ws, last, 1, 1, r2lin)
    gam = Impact(ws, last, 150, 1, r2perm)
    sq = Impact(ws, last, 1, 0.5, r2sqrt)
    eta = imp - gam
    etah = eta - gam / 2

    lam = 0.000001
    c = 1 + lam * sigma ^ 2 / (2 * etah)
    kap = Log(c + Sqr(c ^ 2 - 1))

    Set res = ThisWorkbook.Sheets.Add(After:=ws)
    res.Cells(1, 1).Value = "xi"
    res.Cells(1, 2).Value = xi
    res.Cells(2, 1).Value = "sigma (1 hour)"
    res.Cells(2, 2).Value = sigma
    res.Cells(3, 1).Value = "immediate impact"
    res.Cells(3, 2).Value = imp
    res.Cells(4, 1).Value = "gamma"
    res.Cells(4, 2).Value = gam
    res.Cells(5, 1).Value = "eta"
    res.Cells(5, 2).Value = eta
    res.Cells(6, 1).Value = "eta hat"
    res.Cells(6, 2).Value = etah
    res.Cells(7, 1).Value = "r2 volume"
    res.Cells(7, 2).Value = r2lin
    res.Cells(8, 1).Value = "r2 sqrt volume"
    res.Cells(8, 2).Value = r2sqrt
    res.Cells(9, 1).Value = "kappa"
    res.Cells(9, 2).Value = kap

    res.Cells(11, 1).Value = "X"
    res.Cells(11, 2).Value = "expected loss"
    res.Cells(11, 3).Value = "std of the loss"
    res.Cells(11, 4).Value = "loss / value"
    j = 12
    For Each xs In Array(100, 10000, 200000)
        xt = xs
        For k = 0 To 24
            hold(k) = xt * (Exp(kap * (24 - k)) - Exp(-kap * (24 - k))) / (Exp(kap * 24) - Exp(-kap * 24))
        Next k
        sn2 = 0
        sx2 = 0
        For k = 1 To 24
            sales(k) = hold(k - 1) - hold(k)
            sn2 = sn2 + sales(k) ^ 2
            sx2 = sx2 + hold(k) ^ 2
        Next k
        el = xi * xt + gam * xt ^ 2 / 2 + etah * sn2
        sd = sigma * Sqr(sx2)
        res.Cells(j, 1).Value = xt
        res.Cells(j, 2).Value = el
        res.Cells(j, 3).Value = sd
        res.Cells(j, 4).Value = el / (xt * ws.Cells(last, 5).Value)
        j = j + 1
    Next xs

    res.Cells(16, 1).Value = "hour"
    res.Cells(17, 1).Value = "share of X sold"
    For k = 1 To 24
        res.Cells(16, k + 1).Value = k
        res.Cells(17, k + 1).Value = sales(k) / xt
    Next k
End Sub
