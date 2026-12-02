import json,urllib.request,sys
out={}
for acc in ["P09838","P04053","Q9NP87","Q9JIW4","Q9UGP5","P06746"]:
    u="https://rest.uniprot.org/uniprotkb/%s.json?fields=xref_pdb,protein_name,organism_name,sequence"%acc
    d=json.load(urllib.request.urlopen(u,timeout=60))
    rows=[]
    for x in d.get("uniProtKBCrossReferences",[]):
        if x["database"]!="PDB": continue
        p={k["key"]:k["value"] for k in x.get("properties",[])}
        rows.append({"pdb":x["id"],"method":p.get("Method"),"res":p.get("Resolution"),"chains":p.get("Chains")})
    out[acc]={"organism":d.get("organism",{}).get("scientificName"),
              "name":d.get("proteinDescription",{}).get("recommendedName",{}).get("fullName",{}).get("value"),
              "length":d.get("sequence",{}).get("length"),
              "seq":d.get("sequence",{}).get("value"),
              "n_pdb":len(rows),"pdb":rows}
json.dump(out,open(sys.argv[1],'w'),indent=1)
for a,v in out.items():
    print(a,v["organism"],v["name"],"len",v["length"],"nPDB",v["n_pdb"])
    for r in v["pdb"]: print("   ",r["pdb"],r["method"],r["res"],r["chains"])
