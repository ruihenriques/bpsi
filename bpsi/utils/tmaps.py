'''
@info terminology mappings
@author Rui Henriques
@version 1.0
'''

criterion_map_en = {"#prescriptions":"#prescriptions","#users":"#patients","#boxes":"#boxes",
                    "sales":"expenses (Eur)","ddds_taken":"DIDs","ddds_presc":"DIDs"}
criterion_map_pt = {"#prescriptions":"#prescrições","#users":"#utentes","#boxes":"#caixas",
                    "sales":"volume gastos (Eur)","ddds_taken":"DHDs","ddds_presc":"DHDs"}
drug_class_map = {"antidepressivo":"antidepressant","antipsicotico":"antipsychotic","benzodiazepina":"benzodiazepine"}
drug_map = {'Amissulprida':'Amisulpride','Aripiprazol':'Aripiprazole','Melperona':'Melperone','Olanzapina':'Olanzapine',
            'Paliperidona':'Paliperidone','Quetiapina':'Quetiapine','Risperidona':'Risperidone','Sulpirida':'Sulpiride',
            'Tiaprida':'Tiapride','Ziprasidona':'Ziprasidone','Zotepina':'Zotepine','Ciamemazina':'Ciamemazine',
            'Cloropromazina':'Chlorpromazine','Flufenazina':'Fluphenazine','Levomepromazina':'Levomepromazine',
            'Pimozida':'Pimozide','Fluoxetina':'Fluoxetine','Paroxetina':'Paroxetine','Sertralina':'Sertraline',
            'Fluvoxamina':'Fluvoxamine','Vortioxetina':'Vortioxetine','Milnaciprano':'Milnacipran','Venlafaxina':'Venlafaxine',
            'Duloxetina':'Duloxetine','Amitriptilina':'Amitriptyline','Imipramina':'Imipramine','Maprotilina':'Maprotiline',
            'Nortriptilina':'Nortriptyline','Trimipramina':'Trimipramine','Clomipramina':'Clomipramine','Dosulepina':'Dosulepin',
            'Mianserina':'Mianserin','Mirtazapina':'Mirtazapine','Trazodona':'Trazodone','Moclobemida':'Moclobemide',
            'Reboxetina':'Reboxetine','Clorazepato dipotássico':'Dipotassium chlorazepate','Clorodiazepóxido':'Chlorodiazepoxide'}
spec_map = {'-1':'NA','ANATOMIA PATOLÓGICA':'PATHOLOGIC ANATOMY','ANESTESIOLOGIA':'ANESTHESIOLOGY',
            'ANGIOLOGIA E CIRURGIA VASCULAR':'ANGIOLOGY/VASCULAR SURGERY','CARDIOLOGIA':'CARDIOLOGY','CIRURGIA GERAL':'GENERAL SURGERY',
            'CARDIOLOGIA PEDIÁTRICA':'PEDIATRIC CARDIOLOGY','CIRURGIA CARDIOTORÁCICA':'CARDIOTHORACIC SURGERY',
            'CIRURGIA MAXILO-FACIAL':'MAXILLOFACIAL SURGERY','CIRURGIA PEDIÁTRICA':'PEDIATRIC SURGERY','CLÍNICA GERAL':'GENERAL CLINIC',
            'DERMATO-VENEREOLOGIA':'DERMATO-VENOREOLOGY','ENDOCRINOLOGIA E NUTRIÇÃO':'ENDOCRINOLOGY AND NUTRITION',
            'ESTOMATOLOGIA':'STOMATOLOGY','FARMACOLOGIA CLÍNICA':'CLINICAL PHARMACOLOGY','GASTRENTEROLOGIA':'GASTRONTEROLOGY',
            'GENÉTICA MÉDICA':'MEDICAL GENETICS','GINECOLOGIA':'GYNECOLOGY','GINECOLOGIA/OBSTETRÍCIA':'OBSTETRICS',
            'HEMATOLOGIA CLÍNICA':'CLINICAL HEMATOLOGY','IMUNOALERGOLOGIA':'IMMUNOALLERGOLOGY','IMUNOHEMOTERAPIA':'IMMUNOHEMOTHERAPY',
            'INFECCIOLOGIA':'INFECTIOLOGY','MEDICINA DENTÁRIA':'DENTISTRY','MEDICINA DESPORTIVA':'SPORTS MEDICINE',
            'MEDICINA DO TRABALHO':'WORK MEDICINE','MEDICINA FÍSICA E REABILITAÇÃO':'PHYSICAL MEDICINE',
            'MEDICINA GERAL E FAMILIAR':'GENERAL AND FAMILY MEDICINE','MEDICINA INTERNA':'INTERNAL MEDICINE','MEDICINA LEGAL':'LEGAL MEDICINE',
            'MEDICINA NUCLEAR':'NUCLEAR MEDICINE','MEDICINA TROPICAL':'TROPICAL MEDICINE','MULTIDISCIPLINAR':'MULTIDISCIPLINARY',
            'MÉDICO INTERNO':'INTERNAL PHYSICIAN','NEFROLOGIA':'NEPHROLOGY','NEUROCIRURGIA':'NEUROSURGERY','NEUROLOGIA':'NEUROLOGY',
            'NEURORRADIOLOGIA':'NEURORRADIOLOGY','NÃO ESPECIALISTAS':'NON-SPECIALISTS','OBSTETRÍCIA':'OBSTETRICS',
            'OFTALMOLOGIA':'OPHTHALMOLOGY','ONCOLOGIA MÉDICA':'MEDICAL ONCOLOGY','ORTOPEDIA':'ORTHOPEDICS',
            'OTORRINOLARINGOLOGIA':'OTORHINOLARYNGOLOGY','OUTRAS ESPECIALIDADES':'OTHER SPECIALTIES','PATOLOGIA CLÍNICA':'CLINICAL PATHOLOGY',
            'PEDIATRIA':'PEDIATRICS','PNEUMOLOGIA':'PNEUMOLOGY','PSIQUIATRIA':'PSYCHIATRY','PSIQUIATRIA INFANCIA ADOLESC':'CHILDHOOD PSYCHIATRY',
            'PlÁSTICA E RECONSTRUTIVA':'PLASTIC AND RECONSTRUCTIVE','RADIOLOGIA':'RADIOLOGY','RADIONCOLOGIA':'RADIONCOLOGY',
            'REUMATOLOGIA':'RHEUMATOLOGY','SAÚDE PÚBLICA':'PUBLIC HEALTH','SERVIÇO FÍSICO':'PHYSICAL SERVICE','UROLOGIA':'UROLOGY'}
spec_group_map = {'CARDIOLOGIA':'cardiology','CIRURGIA':'surgery','MEDICINA DO TRABALHO':'work medicine',
                  'MEDICINA GERAL E FAMILIAR':'general practicioners','MEDICINA INTERNA':'internal','NA':'non-identified',
                  'NEFROLOGIA':'nefrology','NEUROLOGIA':'neurology','NÃO ESPECIALISTAS':'non-specialists',
                  'ONCOLOGIA MÉDICA':'oncology','ORTOPEDIA/REUMATOLOGIA':'orthopedy','OUTRAS ESPECIALIDADES':'other specialties',
                  'PNEUMOLOGIA':'penumology','PSIQUIATRIA':'psychiatry'}



