import json
sc=json.load(open('dx04/results/screen.json')); cn=json.load(open('dx04/results/crossnull.json'))
o2=json.load(open('dx04/results/occl2.json')); oc=json.load(open('dx04/results/occl.json'))
NM=sc['nullmeans']; cand=sc['candidates']
EV="execution_log.json#X04 (pdbx_poly_seq_scheme parsed from the deposited mmCIF) and execution_log.json#X07 (per-span SEQRES membership count)"
NR=[]
DIS=[("4I27","A",393,396,"P09838"),("4QZ9","A",390,396,"P09838"),("4QZ9","A",418,423,"P09838"),
 ("5D4B","A",394,396,"P09838"),("5D4B","A",417,423,"P09838"),("7CO6","A",369,381,"Q9NP87"),
 ("7CO6","A",1,137,"Q9NP87"),("4LZD","A",370,380,"Q9NP87"),("4YD1","A",370,380,"Q9NP87"),
 ("2IHM","A",370,384,"Q9JIW4"),("2IHM","A",399,411,"Q9JIW4"),("6GO5","A",385,395,"chimera_author_numbering"),
 ("6GO3","A",420,423,"P09838")]
for pid,ch,lo,hi,ref in DIS:
    NR.append({"id":"NR-DIS-%s-%d"%(pid,lo),"span_ref":ref,"start":lo,"end":hi,"pdb_id":pid,"chain":ch,
      "in_coordinates":False,"in_seqres":True,"cause":"disorder",
      "evidence_cite":"All %d residues of this span appear in the entry's SEQRES (pdbx_poly_seq_scheme mon_id records) and every one of them carries auth_seq_num '.', i.e. present in the construct, absent from the model. Measured: %s."%(hi-lo+1,EV),
      "n_residues":hi-lo+1,"n_in_seqres":hi-lo+1,"n_in_coordinates":0})
for pid in ("6GO3","6GO5"):
    NR.append({"id":"NR-CON-%s"%pid,"span_ref":"P09838","start":378,"end":408,"pdb_id":pid,"chain":"A",
      "in_coordinates":False,"in_seqres":False,"cause":"construct_deletion",
      "evidence_cite":"The mouse TdT sequence of P09838 residues 378-408 (CDILESTFEKFKQPSRKVDALDHFQKCFLIL) is NOT a substring of this entry's SEQRES, while the immediately flanking mouse TdT sequences 373-377 and 409-420 both ARE substrings of the same SEQRES, and the same 378-408 string IS a substring of the SEQRES of wild-type entry 4I27. Measured directly: execution_log.json#X08. What occupies the corresponding author positions instead matches mouse Pol mu Q9JIW4 363-367 and 369-377 exactly (execution_log.json#X06), and the RCSB polymer-entity alignment for this entry reports P09838 132-377 plus P09838 409-510 plus Q9JIW4 363-394 (execution_log.json#X02). These residues were replaced in the construct; they are not disordered within it.",
      "n_residues":31,"n_in_seqres":0,"n_in_coordinates":0,
      "note":"A numbering-based SEQRES scan alone would have mis-called this: 15 of the 31 author positions 378-408 are occupied and modelled in this entry, because the construct renumbers through the insert. Only the sequence test settles it."})
NR.append({"id":"NR-NULL-SAMEPROT","record_type":"same_protein_null","span_ref":"Q9NP87","start":363,"end":382,
 "pdb_id":"2IHM","chain":"A","in_coordinates":True,"in_seqres":True,"cause":None,
 "description":"Same-protein deviation nulls at the nominated positions, measured by TM-align + explicit application of the reported rotation matrix.",
 "whole_chain_mean_deviation_angstrom":{"cross_subfamily_mTdT_vs_hPolmu_T01":NM['T01'],
   "same_protein_same_species_mTdT_4I27_vs_4QZ9_T02":NM['T02'],"same_protein_same_species_mTdT_4I27_vs_5D4B_T07":NM['T07'],
   "same_protein_same_species_hPolmu_7CO6_vs_4YD1_T03":NM['T03'],"same_protein_same_species_hPolmu_4LZD_vs_7CO6_T08":NM['T08'],
   "same_protein_DIFFERENT_species_mPolmu_2IHM_vs_hPolmu_7CO6_T04":NM['T04']},
 "at_the_nominated_span_refB_364_382":{"cross_subfamily":cn[0]['cross_subfamily_refB'],
   "same_protein_different_species":cn[0]['cross_species_polmu_null'],
   "same_protein_same_species":cn[0]['same_species_polmu_null'],
   "n_aligned_positions":cn[0]['n']},
 "verdict":"THE NOMINATED SPAN FAILS THE SAME-PROTEIN NULL ON DEVIATION. Two structures of the same protein from different species (mouse Pol mu 2IHM vs human Pol mu 7CO6) deviate by %.2f A over these positions, which is larger than the %.2f A that mouse TdT and human Pol mu show there. A screen that ranked by per-residue deviation and stopped would have had to discard this region. It is nominated on the occlusion statistic instead (region_nominations.json#NOM-OCCL), which separates them 230 to 21."%(cn[0]['cross_species_polmu_null'],cn[0]['cross_subfamily_refB']),
 "caveat":"This null rests on only %d aligned positions, because mouse Pol mu residues 370-384 are themselves absent from the 2IHM coordinates (null_report.json#NR-DIS-2IHM-370). The null is therefore weak in the one place it matters most, and that weakness is reported rather than used."%cn[0]['n'],
 "evidence_cite":"execution_log.json#T01, #T03, #T04, #T07, #T08, #S10, #S11"})
json.dump(NR,open('null_report.json','w'),indent=1)

# ---------------- rejected_candidates ----------------
RC=[]
EXCL={
 (395,405):("residues of overlap with the nominated span region_nominations.json#NOM-OCCL",4.0,"residues","Not an independent region: this window shares refA 395-398 with the nomination and its own excess deviation (2.96 A) is below the nomination's (5.45 A). It is the C-terminal continuation of the same segment, not a second candidate."),
 (351,361):("minimum heavy-atom distance from this span to the single-stranded DNA in 4I27",16.56,"angstrom","Too far from any nucleic acid to be mechanistically relevant: 16.56 A to the ssDNA in 4I27 and 19.74 A to the DSB substrate in 4QZ9, against 3.45 A for the nomination. Zero atom pairs under 4 A with the template strand in the chimera frame."),
 (475,485):("heavy-atom pairs under 4.0 A between this span and the template strand in the chimera templated frame",2.0,"atom pairs","Clears the deviation screen (excess 2.24 A) and sits 7.22 A from the DSB substrate, but makes only 2 atom contacts under 4 A with the template strand against 230 for the nomination. It is near DNA without occupying the template channel."),
 (280,290):("heavy-atom pairs under 4.0 A between this span and the template strand in the chimera templated frame",9.0,"atom pairs","Contacts the ssDNA at 3.65 A, so it passes the distance filter, but makes 9 template-strand contacts against 230 for the nomination, and its cross-species Pol mu null (0.92 A) is only 2.9-fold below its cross-subfamily deviation (2.64 A)."),
 (420,430):("minimum heavy-atom distance from this span to the DSB substrate in 4QZ9",23.84,"angstrom","Farthest of all screened candidates from any nucleic acid: 23.84 A in 4QZ9, 13.18 A in 4I27, and zero template-strand contacts. Excluded on distance."),
 (317,327):("minimum heavy-atom distance from this span to the single-stranded DNA in 4I27",18.97,"angstrom","18.97 A from the ssDNA, 20.72 A from the DSB substrate, zero template-strand contacts. Excluded on distance."),
 (252,262):("heavy-atom pairs under 4.0 A between this span and the template strand in the chimera templated frame",0.0,"atom pairs","Close to DNA (2.69 A to the ssDNA in 4I27) but makes ZERO contacts with the template strand: it touches the primer, not the template channel. Excluded on occlusion despite passing the distance filter."),
 (209,219):("heavy-atom pairs under 4.0 A between this span and the template strand in the chimera templated frame",0.0,"atom pairs","Closest candidate to the DSB substrate (2.99 A in 4QZ9) yet zero template-strand contacts, and its cross-subfamily deviation (1.54 A) is only 2.2-fold its cross-species Pol mu null (0.70 A). Excluded on occlusion."),
 (236,246):("heavy-atom pairs under 4.0 A between this span and the template strand in the chimera templated frame",0.0,"atom pairs","Zero template-strand contacts and the weakest deviation excess in the screened set (0.88 A). Excluded on occlusion.")}
for i,c in enumerate(cand):
    s,e=c['refA']
    if (s,e)==(379,389): continue
    q,v,u,why=EXCL[(s,e)]
    rb=c['refB']; k=[x for x in cn if x and tuple(x['refA'])==(s,e)]
    RC.append({"id":"RC-%d-%d"%(s,e),
      "span":{"refA":{"accession":"P09838","start":s,"end":e},
              "refB":{"accession":"Q9NP87","start":rb[0],"end":rb[1]}},
      "screen_statistic":{"name":"mean per-residue CA deviation, mouse TdT 4I27 vs human Pol mu 7CO6, over an 11-residue window in the P09838 frame, minus the maximum of the two same-protein mouse-TdT nulls (4I27 vs 4QZ9 and 4I27 vs 5D4B) over the same window","value":round(c['excess'],4)},
      "screen_statistic_detail":{"cross_subfamily_angstrom":round(c['cross_dev'],4),"same_protein_null_max_angstrom":round(c['null_dev'],4),
        "same_protein_different_species_null_angstrom":(round(k[0]['cross_species_polmu_null'],4) if k and k[0]['cross_species_polmu_null'] else None)},
      "substrate_distance_angstrom":round(c['subdist_4I27_A'],3),
      "substrate_distance_detail":{"measured_in":"PDB 4I27 chain A vs chain C single-stranded DNA, native coordinates",
        "second_measurement_4QZ9_DSB_substrate_angstrom":round(c['subdist_4QZ9_A'],3)},
      "occlusion_atom_pairs_lt4A_with_template":c['occlusion_atom_pairs'],
      "exclusion":{"quantity":q,"value":v,"units":u,"reason":why},
      "execution_log_refs":["execution_log.json#S10","execution_log.json#S11"]})
json.dump(RC,open('rejected_candidates.json','w'),indent=1)
print('null_report',len(NR),'rejected',len(RC))
