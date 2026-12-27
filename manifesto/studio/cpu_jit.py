import zipfile, sys
a, b = sys.argv[1:3]
with zipfile.ZipFile(a) as z, zipfile.ZipFile(b, "w", zipfile.ZIP_STORED) as o:
    n = 0
    for i in z.infolist():
        d = z.read(i.filename)
        if i.filename.endswith(".py"):
            n += d.count(b'"cuda:0"') + d.count(b'"cuda"'); d = d.replace(b'torch.device("cuda:0")', b'torch.device("cpu")').replace(b'"cuda:0"', b'"cpu"').replace(b'"cuda"', b'"cpu"')
        o.writestr(i.filename, d)
    print("sostituiti", n)
