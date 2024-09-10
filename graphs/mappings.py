# - coding: utf-8 --
"""
@info terminology mappings
@author Rui Henriques
@version 1.0
"""

from itertools import chain, combinations
import locale
import functools

def get_subsets(iterable, min_len=1, max_len=None):
    s = list(iterable)
    if max_len is None:
        max_len = len(s)
    if len(iterable) < min_len or len(iterable) < max_len:
        return []
    return chain.from_iterable(combinations(s, r) for r in range(min_len, max_len+1))

locale.setlocale(locale.LC_ALL, 'en_US.UTF-8')
gender_plot_colours = {"M": "#2E88B6", "F": "#EFA7AC", "I": "orange"}

variable_map_en = {"gender": "Gender",
                   "age_group": "Age Group",
                   "nuts1": "NUTS I",
                   "nuts2": "NUTS II",
                   "nuts3": "NUTS III",
                   "district": "District",
                   "municipality": "Municipality",
                   "drug_class": "Drug Class",
                   "drug_name": "Drug",
                   "year": "Year",
                   "med_specialty": "Medical Specialty",
                   "spec_group": "Specialisation Group",
                   "spec_major": "Specialisation Major Group",
                   "prescribed_drugs": "Drug Combination",
                   "prescribed_drug_classes": "Drug Class Combination",
                   "count_prescribed_drugs": "Number of Simultaneous Drugs",
                   "count_prescribed_drug_classes": "Number of Simultaneous Drug Classes",
                   "max_count_prescribed_drugs": "Maximum Number of Simultaneous Drugs",
                   "max_count_prescribed_drug_classes": "Maximum Number of Simultaneous Drug Classes",
                   "dispensed_drugs": "Drug Combination",
                   "dispensed_drug_classes": "Drug Class Combination",
                   "count_dispensed_drugs": "Number of Simultaneous Drugs",
                   "count_dispensed_drug_classes": "Number of Simultaneous Drug Classes",
                   "max_count_dispensed_drugs": "Maximum Number of Simultaneous Drugs",
                   "max_count_dispensed_drug_classes": "Maximum Number of Simultaneous Drug Classes",
                   None: "None"}

variable_map_pt = {"gender": "Género",
                   "age_group": "Faixa Etária",
                   "nuts1": "NUTS I",
                   "nuts2": "NUTS II",
                   "nuts3": "NUTS III",
                   "district": "Distrito",
                   "municipality": "Município",
                   "drug_class": "Tipo de Medicamento",
                   "drug_name": "Medicamento",
                   "year": "Ano",
                   "med_specialty": "Especialidade Médica",
                   "spec_group": "Grupo de Especialidades",
                   "spec_major": "Grupo Principal de Especialidades",
                   "prescribed_drugs": "Combinação de Medicamentos",
                   "prescribed_drug_classes": "Combinação de Classes de Medicamentos",
                   "count_prescribed_drugs": "Nº de Medicamentos",
                   "count_prescribed_drug_classes": "Nº de Classes de Medicamentos",
                   "max_count_prescribed_drugs": "Nº Máx. de Medicamentos",
                   "max_count_prescribed_drug_classes": "Nº Máx de Classes",
                   "dispensed_drugs": "Combinação de Medicamentos",
                   "dispensed_drug_classes": "Combinação de Classes de Medicamentos",
                   "count_dispensed_drugs": "Nº de Medicamentos",
                   "count_dispensed_drug_classes": "Nº de Classes de Medicamentos",
                   "max_count_dispensed_drugs": "Nº Máx. de Medicamentos",
                   "max_count_dispensed_drug_classes": "Nº Máx de Classes",
                   None: "Nenhuma"}
    
variable_map = {"EN": variable_map_en,
                "PT": variable_map_pt}

metric_map_en = {"prescription_count": "Prescriptions",
                 "sum_regular_price": "Regular Price (€)",
                 "sum_copayment": "State Copayment (€)",
                 "user_count": "Number of Users",
                 "sum_prescribed_ddds": "Prescribed DDDs",
                 "sum_prescribed_dids": "Prescribed DIDs",
                 "sum_dispensed_ddds": "Dispensed DDDs",
                 "sum_dispensed_dids": "Dispensed DIDs",
                 "sum_prescribed_qty": "Prescribed Boxes",
                 "sum_dispensed_qty": "Dispensed Boxes",
                 "event_count": "Number of Prescribed Combinations",
                 "consumption_ratio": "Consumption Ratio"}

metric_map_pt = {"prescription_count": "Prescrições",
                 "sum_regular_price": "PVP (€)",
                 "sum_copayment": "Comparticipação (€)",
                 "user_count": "Número de Utentes",
                 "sum_prescribed_ddds": "DDDs Prescritos",
                 "sum_prescribed_dids": "DIDs Prescritos",
                 "sum_dispensed_ddds": "DDDs Levantados",
                 "sum_dispensed_dids": "DIDs Levantados",
                 "sum_prescribed_qty": "Caixas Prescritas",
                 "sum_dispensed_qty": "Caixas Levantadas",
                 "event_count": "Número de Combinações de Medicamentos Prescritos",
                 "consumption_ratio": "Rácio de Consumo"}

metric_map = {"EN": metric_map_en,
              "PT": metric_map_pt}

drug_class_map_en = {"Antidepressivo": "Antidepressant",
                     "Antipsicótico": "Antipsychotic",
                     "Ansiolítico": "Anxiolytic",
                     "Sedativo/Hipnótico": "Sedative/Hypnotic",
                     "Estabilizador de humor": "Mood Stabiliser",
                     "Benzodiazepina ou similar": "Benzodiazepine or similar",
                     "Pregabalina": "Pregabalin"}

short_drug_class_map_en = {"Antidepressivo": "Antidep",
                           "Antipsicótico": "Antips",
                           "Ansiolítico": "Anxiol",
                           "Sedativo/Hipnótico": "SedHypn",
                           "Estabilizador de humor": "MS",
                           "Benzodiazepina ou similar": "BZD+",
                           "Pregabalina": "Preg"}

short_drug_class_map_pt = {"Antidepressivo": "Antidep",
                           "Antipsicótico": "Antips",
                           "Ansiolítico": "Ansiol",
                           "Sedativo/Hipnótico": "Sed/Hipn",
                           "Estabilizador de humor": "EstHum",
                           "Benzodiazepina ou similar": "BZD+",
                           "Pregabalina": "Preg"}

drug_class_map = {"EN": drug_class_map_en,
                  "PT": {}}

drug_map_en = {"Amissulprida": "Amisulpride",
               "Aripiprazol": "Aripiprazole",
               "Melperona": "Melperone",
               "Olanzapina": "Olanzapine",
               "Paliperidona": "Paliperidone",
               "Quetiapina": "Quetiapine",
               "Risperidona": "Risperidone",
               "Sulpirida": "Sulpiride",
               "Tiaprida": "Tiapride",
               "Ziprasidona": "Ziprasidone",
               "Zotepina": "Zotepine",
               "Ciamemazina": "Ciamemazine",
               "Clorpromazina": "Chlorpromazine",
               "Flufenazina": "Fluphenazine",
               "Levomepromazina": "Levomepromazine",
               "Pimozida": "Pimozide",
               "Fluoxetina": "Fluoxetine",
               "Paroxetina": "Paroxetine",
               "Sertralina": "Sertraline",
               "Fluvoxamina": "Fluvoxamine",
               "Vortioxetina": "Vortioxetine",
               "Milnaciprano": "Milnacipran",
               "Venlafaxina": "Venlafaxine",
               "Duloxetina": "Duloxetine",
               "Amitriptilina": "Amitriptyline",
               "Imipramina": "Imipramine",
               "Maprotilina": "Maprotiline",
               "Nortriptilina": "Nortriptyline",
               "Trimipramina": "Trimipramine",
               "Clomipramina": "Clomipramine",
               "Dosulepina": "Dosulepin",
               "Mianserina": "Mianserin",
               "Mirtazapina": "Mirtazapine",
               "Trazodona": "Trazodone",
               "Moclobemida": "Moclobemide",
               "Reboxetina": "Reboxetine",
               "Clorazepato dipotássico": "Chlorazepate dipotassium",
               "Clorodiazepóxido": "Chlordiazepoxide",
               "Clorodiazepóxido + Brometo de clidínio": "Chlordiazepoxide/Clidinium bromide",
               "Zuclopentixol": "Zuclopenthixol",
               "Cetazolam": "Ketazolam",
               "Pregabalina": "Pregabalin",
               "Clozapina": "Clozapine",
               "Lítio": "Lithium",
               "Pirlindol": "Pirlindole",
               "Cariprazina": "Cariprazine",
               "Ácido valproico": "Valproic acid",
               "Lamotrigina": "Lamotrigine"}

drug_map = {"EN": drug_map_en,
            "PT": {}}

all_drugs = [
   "Escitalopram",
   "Brotizolam",
   "Diazepam",
   "Paroxetina",
   "Sertralina",
   "Haloperidol",
   "Trazodona",
   "Amitriptilina",
   "Fluoxetina",
   "Lorazepam",
   "Bromazepam",
   "Midazolam",
   "Clorazepato dipotássico",
   "Alprazolam",
   "Flurazepam",
   "Levomepromazina",
   "Clobazam",
   "Quetiapina",
   "Olanzapina",
   "Mirtazapina",
   "Sulpirida",
   "Fluvoxamina",
   "Cloxazolam",
   "Oxazepam",
   "Tiaprida",
   "Venlafaxina",
   "Mexazolam",
   "Clomipramina",
   "Amissulprida",
   "Temazepam",
   "Maprotilina",
   "Dosulepina",
   "Estazolam",
   "Risperidona",
   "Ciamemazina",
   "Citalopram",
   "Duloxetina",
   "Aripiprazol",
   "Loprazolam",
   "Cetazolam",
   "Imipramina",
   "Vortioxetina",
   "Clorodiazepóxido",
   "Melperona",
   "Clorpromazina",
   "Moclobemida",
   "Nortriptilina",
   "Zuclopentixol",
   "Paliperidona",
   "Trimipramina",
   "Zotepina",
   "Flupentixol",
   "Milnaciprano",
   "Ziprasidona",
   "Reboxetina",
   "Pimozida",
   "Pirlindol",
   "Prazepam",
   "Mianserina",
   "Triazolam",
   "Flufenazina",
   "Cariprazina",
   "Clorodiazepóxido + Brometo de clidínio",
   "Clozapina",
   "Lamotrigina",
   "Lítio",
   "Pregabalina",
   "Zolpidem",
   "Ácido valproico"
]

prescribed_drugs_map = {"EN": {",".join(k): 
                               ",".join(sorted(drug_map_en[x] if x in drug_map_en else x for x in k))
                               for k in get_subsets(sorted(all_drugs, key=functools.cmp_to_key(locale.strcoll)), min_len=2, max_len=2)},
                        "PT": {}}

prescribed_drug_classes_map = {"EN": {",".join(k): 
                                      ",".join(sorted(short_drug_class_map_en[x] for x in k))
                                      for k in get_subsets(sorted(short_drug_class_map_en.keys(), key=functools.cmp_to_key(locale.strcoll)), min_len=2, max_len=4)},
                               "PT": {",".join(k): 
                                      ",".join(sorted(short_drug_class_map_pt[x] for x in k))
                                      for k in get_subsets(sorted(short_drug_class_map_pt.keys(), key=functools.cmp_to_key(locale.strcoll)), min_len=2, max_len=4)}}

spec_map_en = {"Desconhecida": "Unknown", 
               "Anatomia Patológica": "Anatomical Pathology", 
               "Anestesiologia": "Anesthesiology", 
               "Angiologia E Cirurgia Vascular": "Angiology and Vascular Surgery",
               "Cardiologia": "Cardiology",
               "Cardiologia Pediátrica": "Paediatric Cardiology",
               "Cirurgia Cardiotorácica": "Cardiothoracic Surgery",
               "Cirurgia Geral": "General Surgery",
               "Cirurgia Maxilo-Facial": "Maxillofacial Surgery",
               "Cirurgia Pediátrica": "Paediatric Surgery",
               "Dermato-Venereologia": "Dermatology and Venereology",
               "Endocrinologia E Nutrição": "Endocrinology and Nutrition",
               "Estomatologia": "Stomatology", 
               "Gastrenterologia": "Gastroenterology",
               "Genética Médica": "Medical Genetics",
               "Ginecologia E Obstetrícia": "Obstetrics and Gynaecology",
               "Hematologia Clínica": "Clinical Haematology",
               "Imunoalergologia": "Immunology and Allergology",
               "Imunohemoterapia": "Immunohaematology",
               "Infecciologia": "Infectious Diseases",
               "Medicina Dentária": "Dentistry",
               "Medicina Desportiva": "Sports Medicine",
               "Medicina Do Trabalho": "Occupational Medicine",
               "Medicina Física E Reabilitação": "Physiatry",
               "Medicina Geral E Familiar": "General Practicioners",
               "Medicina Interna": "General Internal Medicine",
               "Medicina Legal": "Legal Medicine",
               "Medicina Nuclear": "Nuclear Medicine",
               "Medicina Tropical": "Tropical Medicine",
               "Multidisplinar": "Multidisciplinary",
               "Não Especialistas": "Non-Specialists",
               "Nefrologia": "Nephrology",
               "Neurocirurgia": "Neurosurgery",
               "Neurologia": "Neurology",
               "Neurorradiologia": "Neuroradiology",
               "Oftalmologia": "Ophthalmology",
               "Oncologia Médica": "Oncology",
               "Ortopedia": "Orthopaedics",
               "Otorrinolaringologia": "Otorhinolaryngology",
               "Outras Especialidades": "Other Specialties",
               "Patologia Clínica": "Clinical Pathology",
               "Pediatria": "Paediatrics",
               "Cirurgia Plástica Reconstrutiva E Estética": "Plastic, Reconstructive and Aesthetic Surgery",
               "Pneumologia": "Pulmonology",
               "Psiquiatria": "Psychiatry",
               "Pedopsiquiatria": "Paediatric Psychiatry",
               "Radiologia": "Radiology",
               "Radioncologia": "Radiation Oncology",
               "Reumatologia": "Rheumatology",
               "Saúde Pública": "Public Health",
               "Serviço Físico": "Physical Service",
               "Urologia": "Urology"}

spec_map = {"EN": spec_map_en,
            "PT": {}}

spec_group_map_en = {"Cardiologia": "Cardiology",
                     "Cirurgia": "Surgery",
                     "Medicina Do Trabalho": "Occupational Medicine",
                     "Medicina Geral E Familiar": "General Practicioners",
                     "Medicina Interna": "General Internal Medicine",
                     "Desconhecido": "Unknown",
                     "Nefrologia": "Nephrology",
                     "Neurologia": "Neurology",
                     "Não Especialistas": "Non-Specialists",
                     "Oncologia Médica": "Oncology",
                     "Ortopedia E Reumatologia": "Orthopedy and Rheumatology",
                     "Outras Especialidades": "Other Specialties",
                     "Pneumologia": "Pulmonology",
                     "Psiquiatria": "Psychiatry"}

spec_group_map = {"EN": spec_group_map_en,
                  "PT": {}}

spec_major_map_en = {"Medicina Geral E Familiar": "General Practicioners",
                     "Medicina Interna": "General Internal Medicine",
                     "Desconhecido": "Unknown",
                     "Neurologia": "Neurology",
                     "Outras Especialidades": "Other Specialties",
                     "Psiquiatria": "Psychiatry"}

spec_major_map = {"EN": spec_major_map_en,
                  "PT": {}}

label_map = {"med_specialty": spec_map,
             "spec_group": spec_group_map,
             "spec_major": spec_major_map,
             "drug_name": drug_map,
             "drug_class": drug_class_map,
             "prescribed_drugs": prescribed_drugs_map,
             "dispensed_drugs": prescribed_drugs_map,
             "prescribed_drug_classes": prescribed_drug_classes_map,
             "dispensed_drug_classes": prescribed_drug_classes_map}

language_map = {"PT": "Português", "EN": "English"}

message_map_en = {"metric": "Choose the metric to observe:",
                  "variable": "Choose the variable to group the data by:",
                  "divide_variable": "Optionally, choose a variable to split the grouped data by:",
                  "stacked": "Keep the split data stacked in the graph? (Yes - Y/S; No - N) ",
                  "invalid_choice": "Invalid choice, please try again!",
                  "ordering": "Impose a metric-related ordering of the values:",
                  "img_path": "Choose a path to save your graph (press Enter to show it on-screen): "}

message_map_pt = {"metric": "Escolha a métrica a observar:",
                  "variable": "Escolha a variável para agrupar os dados:",
                  "divide_variable": "Opcionalmente, escolha uma variável para dividir os dados agrupados:",
                  "stacked": "Manter os dados divididos empilhados no gráfico? (Sim - S/Y; Não - N) ",
                  "invalid_choice": "Escolha inválida, por favor tente de novo!",
                  "ordering": "Estabeleça uma ordem para os resultados com base na métrica selecionada:",
                  "img_path": "Escreva um caminho para guardar o gráfico (carregue no Enter para o mostrar no ecrã): "}

message_map = {"EN": message_map_en,
               "PT": message_map_pt}

boolean_map = {"S": True, "Y": True, "N": False}

ordering_map_en = {True: "Ascending",
                   False: "Descending",
                   None: "None"}

ordering_map_pt = {True: "Ascendente",
                   False: "Descendente",
                   None: "Nenhuma"}

ordering_map = {"EN": ordering_map_en,
                "PT": ordering_map_pt}