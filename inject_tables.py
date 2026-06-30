import json
import os

tables = {
    "Table 6.1": """<table border="1">
<tr><th>Sector</th><th>PPP Project structure</th><th>State and Year PPP Contract Signed</th><th>Government / Public Sector Entity / Entities</th><th>Private Sector Promoter / Sponsor / Consortium Members</th><th>Project Cost</th><th>Concession Period</th></tr>
<tr><td rowspan="3">Sewerage</td><td>Construction Contract (Underground Sewerage System)</td><td rowspan="3">Tamil Nadu 2000</td><td rowspan="3">Alandur Municipality and the Tamil Nadu Urban Infrastructure Financial Services Limited (TNUIFSL)</td><td rowspan="2">IVRCL Infrastructures and Projects Ltd.</td><td rowspan="2">Rs. 34.6 crores Sewerage Network</td><td rowspan="2">O&M Contract 5 years</td></tr>
<tr><td>O&M Contract (Underground Sewerage System)</td></tr>
<tr><td>Build-Operate Transfer (BOT) Annuity (Sewage Treatment Plant)</td><td>V A Tech Wabag Technologies Ltd.</td><td>Rs. 6.68 crores Sewage Treatment Plant</td><td>BOT Annuity 14 years</td></tr>
</table>""",

    "Table 6.2": """<table border="1">
<tr><th>Sr. No.</th><th>Parameter</th><th>Situation before PPP intervention</th><th>Situation after PPP intervention</th></tr>
<tr><td>1.</td><td>Urban service</td><td>No sewerage system for a population of 165,000</td><td>120 km of underground sewerage system, pumping stations and an STP of 24 MLD</td></tr>
<tr><td>2.</td><td>Urban service</td><td>Water borne sanitation facilities, septic/holding tanks for disposal of night soil</td><td>Underground sewerage system with direct connection to each household</td></tr>
<tr><td>3.</td><td>Urban service</td><td>Unregulated disposal of sewerage in storm water drainage and low lying areas</td><td>Modern sewerage treatment plant designed to international standards.</td></tr>
<tr><td>4.</td><td>Environment and health</td><td>Open storm water drains stagnating in outer areas of town – environmental and health hazard</td><td>Underground sewerage system has eliminated risk of mosquitoes and related diseases for the citizens of Alandur and surrounding areas.</td></tr>
<tr><td>5.</td><td>Environment and health</td><td>Contamination of underground water sources due to open drains</td><td>Almost 100% eradication of ground water contamination through underground sewerage system and waste water treatment plant.</td></tr>
<tr><td>6.</td><td>Public participation</td><td>-</td><td>Rs. 12 crores out of the capital cost was through public contribution</td></tr>
</table>""",

    "Table 6.3": """<table border="1">
<tr><th>Sector</th><th>PPP Project structure</th><th>State and Year PPP Contract Signed</th><th>Government / Public Sector Entity / Entities</th><th>Private Sector Promoter / Sponsor / Consortium Members</th><th>Project Cost</th><th>Concession Period</th></tr>
<tr><td>Water & Sewage</td><td>BOT (includes Design and Finance)</td><td>West Bengal 2007</td><td>Kolkata Metropolitan Development Authority (KMDA) and Nabadiganta Industrial Township Authority (NDITA)</td><td>Jamshedpur Utilities and Services Company Limited and Voltas Limited</td><td>Rs.70.09 crores</td><td>30 years</td></tr>
</table>""",

    "Table 6.4": """<table border="1">
<tr><th>Sector</th><th>PPP Project structure</th><th>State and Year PPP Contract Signed</th><th>Government / Public Sector Entity / Entities</th><th>Private Sector Promoter / Sponsor / Consortium Members</th><th>Project Cost</th><th>Concession Period</th></tr>
<tr><td>Water & Sewage</td><td>Concession Contract (Water Treatment, Distribution, Tariff Collection, Facility Improvement, Overall Management)</td><td>Manila, Philippines 1997</td><td>Manila Metropolitan Waterworks and Sewerage System (MWSS)</td><td>Maynilad Water Services, Inc. Manila Water Company, Inc.</td><td>About 30 billion pesos (1.2 billion dollars in 1997) over the concession period</td><td>Concession Contract – 25 years</td></tr>
</table>""",

    "Table 6.5": """<table border="1">
<tr><th>Business Schemes of PPP</th><th>Owner of Assets</th><th>Operation & Maintenance</th><th>Investor</th><th>Business Risk</th><th>Contract Term</th></tr>
<tr><td>Service contract*</td><td>Public</td><td>Private/Public</td><td>Public</td><td>Public</td><td>1-2 years</td></tr>
<tr><td>Management contract</td><td>Public</td><td>Private</td><td>Public</td><td>Public</td><td>3-5 years</td></tr>
<tr><td>Lease contract</td><td>Public</td><td>Private</td><td>Public</td><td>Share</td><td>8-15 years</td></tr>
<tr><td>Concession contract</td><td>Public</td><td>Private</td><td>Private</td><td>Private</td><td>25-30 years</td></tr>
<tr><td>BOT/BOO contract</td><td>Private/Public</td><td>Private</td><td>Private</td><td>Private</td><td>20-30 years</td></tr>
</table>""",

    "Table 6.6": """<table border="1">
<tr><th>Government and Civic Society</th><th>Private Developers</th></tr>
<tr><td>1. Look at Private Sector for Capital Infusion</td><td>1. Lack of reliable baseline information<br>a) Haste in bidding out the projects to avail funds under the schemes<br>b) Inadequate technical studies while preparing DPRs<br>c) Has impacted the due diligence prior to bidding<br>d) Landed cost much higher than estimated by the Government agency</td></tr>
<tr><td>2. Concern about loss of control</td><td>2. Technology prescribed by the Government Agency</td></tr>
<tr><td>3. Resistance to levy or increase of user Charges</td><td>3. Payment guarantee</td></tr>
<tr><td>4. Conditions of assets on handing over</td><td>4. No business case</td></tr>
<tr><td>5. Civil Society-Tariff Implications</td><td>5. Obtaining applicable permits</td></tr>
<tr><td>6. General Acceptance by the community</td><td></td></tr>
</table>""",

    "Table 6.7": """<table border="1">
<tr><th>No</th><th colspan="3">Financial Close</th></tr>
<tr><td></td><td>Economic Features of the project</td><td>System of Financing</td><td>Externalities of the project</td></tr>
<tr><td>1</td><td>Characteristics of the infrastructure being constructed</td><td>Robustness of the take or pay arrangement</td><td>Proven Technology</td></tr>
<tr><td>2</td><td>Capacity ( development and financial ) of the sponsor or its associates</td><td>Commitments of financial guarantees from the Government</td><td>Degree of exposure of the project to political risks</td></tr>
<tr><td>3</td><td>Ability of the project to generate cash flows</td><td>Mechanism for managing the project's cash flows</td><td>Legal and regulatory framework within which the project is to be developed</td></tr>
<tr><td>4</td><td>Structuring framework demand or cost</td><td>Arrangement for risk allocation envisaged in the project</td><td>Effects of social decisions</td></tr>
<tr><td colspan="4">Resulted in conservative lending / equity participation<br>DE ratio 1.5 : 1 or lower<br>Interest rates 13 to 14 %<br>Need for corporate guarantee<br>In cost based models – working capital loan being extended.</td></tr>
</table>""",

    "Table 6.8": """<table border="1">
<tr><td>
<ul>
<li>Public Funding
<ul><li>Cost based models could be adopted for developing the projects</li><li>Could ease financing arrangements as the developers would need to raise working capital</li></ul>
</li>
<li>Tariff Determination
<ul><li>Tariff regime ranges from part of property tax / water charges</li><li>Could be levied separately as the beneficiaries and benefits can be identified</li></ul>
</li>
<li>Setting up of a regulator for water supply and sanitation sector (pricing & service)</li>
<li>Adequate project development activities prior to bidding</li>
<li>Balanced sharing of risks</li>
<li>Payment guarantee mechanism</li>
<li>Allowing private partner to implement a technology of its choice</li>
<li>Developing of model contract documents</li>
</ul>
</td></tr>
</table>"""
}

# Mapping table to heading/sections where they belong
mappings = {
    "6.6.1.1 Alandur Sewerage Project": ["Table 6.1", "Table 6.2"],
    "6.6.1.2 Salt Lake Water Supply and Sewage Disposal System": ["Table 6.3"],
    "6.6.2.1 Manila Water Supply Project (Philippines)": ["Table 6.4"],
    "6.7 POTENTIAL PPP MODELS": ["Table 6.5"],
    "6.11 EXPECTATIONS FROM A PPP PROJECT": ["Table 6.6"],
    "6.13 FINANCING OF PPP PROJECTS": ["Table 6.7"],
    "6.14 ENABLERS": ["Table 6.8"]
}

def inject():
    path = r"c:\Users\Akshith Srinivas\small-chunk-pdf\outputs\Chapter 6_1.jsonl"
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        
    out = []
    for line in lines:
        try:
            data = json.loads(line)
            heading = data.get("heading", "")
            
            # Find if this heading gets any tables
            assigned_tables = mappings.get(heading, [])
            
            if assigned_tables:
                html_snippets = []
                for t in assigned_tables:
                    html_snippets.append(tables[t])
                    
                data["table_html"] = " ".join(html_snippets)
                data["has_table"] = True
                out.append(json.dumps(data, ensure_ascii=False) + '\n')
            else:
                out.append(line)
        except Exception as e:
            out.append(line)
            
    with open(path, 'w', encoding='utf-8') as f:
        f.writelines(out)
    print("Injected tables successfully.")

if __name__ == "__main__":
    inject()
