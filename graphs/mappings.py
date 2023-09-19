# - coding: utf-8 --
"""
@info terminology mappings
@author Rui Henriques
@version 1.0
"""

criterion_map_en = {"#prescriptions": "#prescriptions", "#users": "#patients", "#boxes": "#boxes",
                    "sales": "expenses (Eur)", "ddds_taken": "DIDs", "ddds_presc": "DIDs"}
criterion_map_pt = {"#prescriptions": "#prescrições", "#users": "#utentes", "#boxes": "#caixas",
                    "sales": "volume gastos (Eur)", "ddds_taken": "DHDs", "ddds_presc": "DHDs"}

visits_map = {"int": "internment", "urg": "urgencies", "con": "speciality consultations", "csp": "primary care"}

variable_map_en = {"gender": "Gender",
                   "age_group": "Age Group",
                   "nuts1": "NUTS I",
                   "nuts2": "NUTS II",
                   "district": "District",
                   "drug_type": "Drug Type",
                   "drug_name": "Drug",
                   "year": "Year",
                   "med_specialty": "Medical Specialty",
                   "presc_details": "Prescribed Drugs"}

variable_map_pt = {"gender": "Género",
                   "age_group": "Faixa Etária",
                   "nuts1": "NUTS I",
                   "nuts2": "NUTS II",
                   "district": "Distrito",
                   "drug_type": "Tipo de Medicamento",
                   "drug_name": "Medicamento",
                   "year": "Ano",
                   "med_specialty": "Especialidade Médica",
                   "presc_details": "Medicamentos Prescritos"}
    
variable_map = {"EN": variable_map_en,
                "PT": variable_map_pt}

metric_map_en = {"prescription_count": "Prescriptions",
                 "sum_regular_price": "Regular Price (€)",
                 "sum_copayment": "State Copayment (€)",
                 "user_count": "Users",
                 "sum_prescribed_dids": "Prescribed DIDs",
                 "sum_dispensed_dids": "Dispensed DIDs",
                 "count_presc_details": "..."}

metric_map_pt = {"prescription_count": "Prescrições",
                 "sum_regular_price": "PVP (€)",
                 "sum_copayment": "Comparticipação (€)",
                 "user_count": "Utentes",
                 "sum_prescribed_dids": "DIDs Prescritos",
                 "sum_dispensed_dids": "DIDs Levantados",
                 "count_presc_details": "..."}

metric_map = {"EN": metric_map_en,
              "PT": metric_map_pt}

drug_class_map_en = {"Antidepressivo": "Antidepressant",
                     "Antipsicótico": "Antipsychotic",
                     "Benzodiazepina": "Benzodiazepine"}

drug_type_map = {"EN": drug_class_map_en,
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
               "Cloropromazina": "Chlorpromazine",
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
               "Clorazepato dipotássico": "Dipotassium chlorazepate",
               "Clorodiazepóxido": "Chlorodiazepoxide"}

drug_map = {"EN": drug_map_en,
            "PT": {}}

spec_map_en = {"-1": "Unknown", 
               "Anatomia Patológica": "Anatomical Pathology", 
               "Anestesiologia": "Anesthesiology", 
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
               "Ginecologia/Obstetrícia": "Obstetrics and Gynaecology",
               "Hematologia Clínica": "Clinical Haematology",
               "Imunoalergologia": "Immunology and Allergology",
               "Imunohemoterapia": "Immunohaematology",
               "Infecciologia": "Infectious Diseases",
               "Medicina Dentária": "Dentistry",
               "Medicina Desportiva": "Sports Medicine",
               "Medicina Do Trabalho": "Occupational Medicine",
               "Medicina Física E De Reabilitação": "Physiatry",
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
               "Plástica E Reconstrutiva": "Plastic, Reconstructive and Aesthetic Surgery",
               "Pneumologia": "Pulmonology",
               "Psiquiatria": "Psychiatry",
               "Psiquiatria Infancia Adolesc": "Paediatric Psychiatry",
               "Radiologia": "Radiology",
               "Radioncologia": "Radiation Oncology",
               "Reumatologia": "Rheumatology",
               "Saúde Pública": "Public Health",
               "Serviço Físico": "Physical Service",
               "Urologia": "Urology"}

spec_map_pt = {"-1": "Desconhecida"}

spec_map = {"EN": spec_map_en,
            "PT": {}}

spec_group_map_en = {"Cardiologia": "Cardiology",
                     "Cirurgia": "Surgery",
                     "Medicina Do Trabalho": "Occupational Medicine",
                     "Medicina Geral E Familiar": "General Practicioners",
                     "Medicina Interna": "General Internal Medicine",
                     "Na": "Unknown",
                     "Nefrologia": "Nephrology",
                     "Neurologia": "Neurology",
                     "Não Especialistas": "Non-Specialists",
                     "Oncologia Médica": "Oncology",
                     "Ortopedia/Reumatologia": "Orthopedy",
                     "Outras Especialidades": "Other Specialties",
                     "Pneumologia": "Pulmonology",
                     "Psiquiatria": "Psychiatry"}

spec_group_map_pt = {"Na": "Desconhecido"}

spec_group_map = {"EN": spec_group_map_en,
                  "PT": spec_group_map_pt}

spec_major_map_en = {"Medicina Geral E Familiar": "General Practicioners",
                     "Medicina Interna": "General Internal Medicine",
                     "Na": "Unknown",
                     "Neurologia": "Neurology",
                     "Outras Especialidades": "Other Specialties",
                     "Psiquiatria": "Psychiatry"}

spec_major_map_pt = {"Na": "Desconhecido"}

spec_major_map = {"EN": spec_major_map_en,
                  "PT": spec_major_map_pt}

label_map = {"med_specialty": spec_map,
             "med_specialty_group": spec_group_map,
             "med_specialty_major": spec_major_map,
             "drug_name": drug_map,
             "drug_type": drug_type_map,
             "presc_details": {"PT": {}, "EN": {}}}