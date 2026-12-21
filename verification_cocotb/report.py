from pathlib import Path
import xml.etree.ElementTree as ET
import re, yaml
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

log = Path("run.log").read_text(errors="replace")
inputs = yaml.safe_load(Path("config.yaml").read_text())["data"]
cases = {c.get("name"):c for c in ET.parse("results.xml").iter("testcase")}
book = Workbook()
sheet = book.active
sheet.title = "Plan et résultats"
sheet.append(["ID","Exigence et critère","Test Python","Verdict","Octets validés"])
plan = [
    ("TX-01","Émettre sur TX l’octet écrit par AXI à l’adresse 0.","axi_to_tx","TX OK"),
    ("RX-01","Relire à l’adresse 0 chaque octet injecté sur RX.","rx_to_axi","RX OK"),
    ("PERF-01","Mesurer le délai avant le bit de départ, TX au repos. Vérifier aussi chaque octet émis. Aucun seuil de performance imposé.","tx_start_latency","DELAY")]
valid=True
for ref,goal,name,tag in plan:
    case=cases.get(name)
    observed=re.findall(r'\b'+tag+r' ([0-9A-F]{2})\b',log)
    ok=case is not None and len(case)==0 and [int(v,16) for v in observed]==inputs and bool(inputs)
    valid &= ok
    sheet.append([ref,goal,name,"PASS" if ok else "À vérifier",len(observed)])
# EXTRA
hits=re.findall(r'BIN (TX|RX) (ZERO|LOW|HIGH|MAX) ([0-9A-F]{2}) checks=(\d+)',log)
groups={(d,k) for d,k,_,n in hits if int(n)>0}
case=cases.get('random_stalls')
passed=case is not None and len(case)==0 and len(groups)==8
valid &= passed
sheet.append(['AXI-03','Quatre classes par sens, réponse maintenue pendant le blocage.','random_stalls','PASS' if passed else 'À vérifier',len(hits)])
cov=book.create_sheet('Couverture')
cov.append(['Sens','Classe','Plage hex.','Octet observé','Assertion','Contrôles réussis'])
for d,k,x,n in hits:
    cov.append([d,k,dict(ZERO='00',LOW='01–7F',HIGH='80–FE',MAX='FF')[k],'0x'+x,'B_HOLD' if d=='TX' else 'R_HOLD',int(n)])
cov.append(['Bilan',f'{len(groups)}/8','Sens × classe','','Total',sum(int(t[-1]) for t in hits)])
delay=book.create_sheet("Latence TX")
delay.append(["Essai","Octet hex.","Délai (ns)","Cycles à 100 MHz"])
for i,(byte,ns) in enumerate(re.findall(r'DELAY ([0-9A-F]{2}) ([0-9.]+) ns',log),1):
    delay.append([i,'0x'+byte,float(ns),float(ns)/10])
for s,widths in [(cov,[14,16,22,21,18,24]),(sheet,[16,55,26,17,21]),(delay,[15,20,20,25])]:
    s.freeze_panes='A2'
    for i,width in enumerate(widths,1):
        s.column_dimensions[get_column_letter(i)].width=width
    for row in s:
        head=row[0].row==1
        s.row_dimensions[row[0].row].height=32 if head or s==delay else 59
        for c in row:
            c.font=Font(name='Calibri',size=11,bold=head or c.column==1,color='FFFFFF' if head else '14344B')
            c.fill=PatternFill('solid',fgColor='153850' if head else 'BCEBDD' if c.value=='PASS' else 'F0F6FA' if c.row%2==0 else 'FFFFFF')
            c.alignment=Alignment(wrap_text=True,vertical='center',indent=1)
book.save("Rapport_Cocotb.xlsx")
raise SystemExit(0 if valid and delay.max_row==len(inputs)+1 else 1)
