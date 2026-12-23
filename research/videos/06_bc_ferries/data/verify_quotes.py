"""Checks that every key quote/number in RESEARCH.md is really in the saved source, and prints the PDF page it is on. Exit code 1 if any is missing."""
import re,csv,sys,os
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','sources')
P=lambda f:os.path.join(S,'primary',f)
C=[
('No backup in peak season',P('nmv_application.txt'),"11 major vessels are fully utilized throughout the peak season without any backup available in the event of an unplanned outage"),
('Queen of Coquitlam 1980',P('nmv_application.txt'),"COQ crashed onto its side when a support beam failed. As a result, the engine room and the drydock were flooded, a small fire broke out and the ship leaned heavily against the dock wall"),
('QNW stretched 1973',P('nmv_application.txt'),"NW was stretched at Burrard Drydock, adding a 25 metre mid-section"),
('QNW lifted 1991',P('nmv_application.txt'),"NW was lifted (3 metre-high upper car deck installed)"),
('QNW to 2021',P('nmv_application.txt'),"NW underwent a major retrofit to keep it in service until at least 2021"),
('QNW 2023 life extension',P('nmv_application.txt'),"NW underwent life extension work to delay retirement"),
('QNW 2024 propeller',P('nmv_application.txt'),"NW lost a propeller, forcing its immediate and prolonged removal from service"),
('Oak Bay cotter pin',P('nmv_application.txt'),"missing cotter pin was to blame"),
('80% propulsion/auxiliary',P('nmv_application.txt'),"over 80 percent of all sailings cancelled due to a technical incident"),
('Relief vessel would help (regulator)',P('order_25_01.txt'),"The Commissioner agrees that a relief vessel would improve resiliency, provide maintenance flexibility and reduce the risk of lengthy service disruptions"),
('Unreasonably expensive (regulator)',P('order_25_01.txt'),"underutilized except for peak season, would be unreasonably expensive"),
('All options 12 ships by 2037',P('order_25_01.txt'),"all four options have an additional vessel added to the major fleet for a total of 12 vessels by 2037"),
('Not essential / not prudent',P('order_25_01.txt'),"not essential for safe and reliable service and is not fiscally prudent"),
('No formal vision',P('order_25_01.txt'),"The government does not currently have a formal and explicit future vision"),
('Insurance policy (consultants)',P('mmk_report.txt'),"represents a valuable “insurance policy” for BC Ferries and its customers"),
('Twelfth ship dropped',P('pt7_submission_2026-09-30.txt'),"The Summit Class program assumed a 7-ship build, introducing a 12th Major route vessel into the fleet"),
('Only 6 ships',P('pt7_submission_2026-09-30.txt'),"no longer required or reflected in the PT7 Capital Plan with only 6 ships being proposed"),
('Second-oldest fleet',P('pt7_submission_2026-09-30.txt'),"BC Ferries operates the second-oldest fleet in the world"),
('12 vessels 45+',P('pt7_submission_2026-09-30.txt'),"12 vessels are 45 years of age or older. Six of those vessels serve the Major routes"),
('214 major-route sailings FY2026',P('pt7_submission_2026-09-30.txt'),"despite 214 sailings being cancelled due to mechanical issues"),
('Age not a strong predictor',P('pt7_submission_2026-09-30.txt'),"not a strong predictor"),
('Limited ability to add redundancy',P('pt7_submission_2026-09-30.txt'),"limited ability to add redundancy before new assets enter service"),
('Debt $2B to $4B',P('pt7_submission_2026-09-30.txt'),"debt could increase from approximately $2 billion to over $4 billion"),
('Fares 9.2% / 42%',P('pt7_submission_2026-09-30.txt'),"average fares would need to increase by 9.2 per cent annually"),
('$500M ends 2028',P('pt7_submission_2026-09-30.txt'),"does not assume that this one-time funding continues beyond March 31, 2028"),
('$3B cut or deferred',P('pt7_submission_2026-09-30.txt'),"Reduced or deferred more than $3 billion"),
('Down 42% (annual report)',P('ar_fy2026.txt'),"dropped by 42% year-over-year"),
('Lack of relief vessels (annual report)',P('ar_fy2026.txt'),"as well as the lack of relief vessels, continues to put pressure on system reliability"),
('Contracts under review',P('mandate_letter_2026-11-24.txt'),"Review current fleet renewal contracts and launch a BC Ferries Fleet Renewal Strategy to direct ferry and vessel-production work to B.C."),
('Independent review',P('mandate_letter_2026-11-24.txt'),"Commission an independent review of BC Ferries capital costs, administrative and operating costs, executive compensation and governance structure"),
('Passenger charter',P('mandate_letter_2026-11-24.txt'),"Establish a Passenger Charter of Rights with clear standards for reliability"),
('1990 backup quote (CBC)',os.path.join(S,'cbc-2026-05-highway-on-the-sea.txt'),"They don’t even have the backups, if one were to break down"),
('No redundancy (CBC)',os.path.join(S,'cbc-2026-nine-years-data.txt'),"Right now, we do not have any redundancy in our system"),
('Parts fabricated (CBC)',os.path.join(S,'cbc-2026-nine-years-data.txt'),"Most of them have to be fabricated"),
('Struggled last two months (CBC)',os.path.join(S,'cbc-2026-nine-years-data.txt'),"in the last two months we've really struggled"),
]
n=lambda t:re.sub(r'[\s\u00a0]+',' ',t.replace('’',"'").replace('‘',"'").replace('“','"').replace('”','"')).lower()
def clean(p): return re.sub(r'British Columbia Ferry Services Inc\..{0,400}?(?=\n)|Performance Term 7 Submission[^\n]*|BC Ferry Commission/[^\n]*|Coastal Ferry Act Section 55[^\n]*','',p)
bad=0; out=[]
for name,f,q in C:
    t=open(f,errors='replace').read(); pages=t.split('\f'); hit=None
    for i,p in enumerate(pages):
        if n(q) in n(clean(p)): hit=i+1; break
    if hit is None and n(q) in n(clean('\n'.join(pages))): hit='spans pages'
    bad+=hit is None; out.append([name,os.path.relpath(f,S),hit if len(pages)>1 else 'web page',q]); print('OK  ' if hit else 'MISSING',name,'| page',hit if len(pages)>1 else '-')
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'quote_locations.csv'),'w',newline='') as h: c=csv.writer(h); c.writerow(['claim','source_file','pdf_page','exact_text']); c.writerows(out)
print(len(C)-bad,'of',len(C),'found'); sys.exit(bad>0)
