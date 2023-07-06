# - coding: utf-8 --
'''
@info reporting
@author Rui Henriques
@version 1.0
'''

def figures_to_html(figs, filename="dashboard", maps=False):
    dashboard = open(filename+".html", 'w')
    dashboard.write("<html><head><style>.myDiv{width:90%;margin:30}.mTop{margin-top:40}</style></head>")
    dashboard.write("<body><div class=\"myDiv\">\n")
    for (fname,fig) in figs:
        if maps: inner_html = fig
        else: inner_html = fig.to_html().split('<body>')[1].split('</body>')[0]
        fig.write_image(filename+"_"+fname+".pdf",format='pdf',scale=2) #".pdf"
        dashboard.write("<div class=\"mTop\">"+inner_html+"</div>")
    dashboard.write("</div></body></html>\n")
    
if __name__ == '__main__':
    
    from bpsi.report.epidemiology import c01_drugs_major, c02_demography, c03_geography, c04_specialty, c05_hospitalizations, c06_economic
    #figures_to_html(c01_drugs_major.get_figures(),filename="data/v1_01_drugs_major")
    #figures_to_html(c02_demography.get_figures(),filename="data/v1_02_demography")
    #figures_to_html(c03_geography.get_figures(),filename="data/v1_03_geography")
    #figures_to_html(c04_specialty.get_figures(),filename="data/v1_04_specialty")
    #c05_hospitalizations.get_figures("data/v1_05_hospitalizations")
    #figures_to_html(c06_economic.get_figures(),filename="data/v1_06_economic")
    
    from bpsi.report.malprescription import c00_poliprescription, c02_drugs_pop, c03_economic_pop, c04_demography_pop
    from bpsi.report.malprescription import c05_geography_pop, c06_specialty_pop, c07_hospitalizations_pop 
    figures_to_html(c00_poliprescription.get_figures(),filename="data/v2_00_poliprescription")
    #figures_to_html(c02_drugs_pop.get_figures(),filename="data/v2_02_drugs_pop")
    #figures_to_html(c03_economic_pop.get_figures(),filename="data/v2_03_economic_pop")
    #figures_to_html(c04_demography_pop.get_figures(),filename="data/v2_04_demography_pop")
    #figures_to_html(c05_geography_pop.get_figures(),filename="data/v2_05_geography")
    #figures_to_html(c06_specialty_pop.get_figures(),filename="data/v2_06_specialty_pop")
    #c07_hospitalizations_pop.get_figures("data/v2_07_hospitalizations_pop")