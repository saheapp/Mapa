# distrito, ciudades (la primera es cabecera), regiones con sus poblados, estadio por ciudad
def _r(t):return {a.split(':')[0]:a.split(':')[1].split() for a in t.split(';')}
DIST=[
('Tarlam',['Ponun','Doolgota'],_r('Holk:Atalanta Michat Gälbuell;Zvaas:Lämoell Golut Merisa;Driis:Falvin Bostin;Mëlsuell:Duulmell Glonvater'),{},{'Ponun':'Spardt Coerno','Doolgota':'Pisokma Tarlam'}),
('Kalar',['Kalar','Dorelo','Tarno'],_r('Zaal:Altoxan Boras Prelo;Sveit:Hebe Paisley Tuunbell;Draal:Tölbrell Dëbrell Olev;Zorf:Pälmuell Bröbell;Morgant:Bono Asniberg'),{},{'Kalar':'Spardt Kalar','Dorelo':'Spardt Wasich'}),
('Volsin',['Neselo','Boskawha'],_r('Kriv:Dulmo Foulon Telar;Kevro:Tälmell Säbrell Connelie;Bruul:Prato Märuell;Klarv:Bleiche Roubaix;Butte:Sörbell Frölmell'),{},{'Neselo':'Spardt Saalt'}),
('Dorev',['Brëmell','Zilato'],_r('Foen:Steg Brunnen Siriuros;Kord:Lëtruell Walke Amrel;Vraan:Nora Nörbell;Hölbruell:Aethra Gulvira'),{},{'Brëmell':'Spardt Maridpa'}),
('Lemar',['Kaleto','Mireto'],_r('Golm:Sëlpoell Rööbell Atlas;Firsat:Göbrell Ceral Ruumell;Verst:Coshocton Pëtruell;Dëlsell:Bruunsell Telogrujs'),{},{'Kaleto':'Spardt Mitropolit fon Kaleto'}),
('Nesvik',['Torelo','Boskweg'],_r('Maalt:Siari Hesto Juvar;Ostin:Biella Ervos Tourcoing;Kliin:Tämpuell Izel;Tärmell:Rokkvallei Lodz'),{},{'Torelo':'Spardt Miravia'}),
('Sorvad',['Blunwakh','Zirono'],_r('Traav:Imral Dömpell Lund;Kelfa:Vadmal Tolven Mölbell;Peskl:Fräbuell Silbäell;Pöluell:Kira Hëlmäell'),{},{'Blunwakh':'Spardt Vospin','Zirono':'Spardt Akvenstrol'}),
('Zilvar',['Vako','Akkerwakh'],_r('Naav:Gorsel Hömpell Enschede;Firdas:Firdell Bölmuell Ronse;Spriil:Säbuell Mölsell;Lufzincreek:Lufzincreek Lufzinto'),{},{'Vako':'Spardt fon Doolg'})]
# sitio de cada ciudad (lon, lat), sobre rios o nudos reales del terreno
SITIO={'Ponun':(-90.27,38.63),'Doolgota':(-91.10,39.25),'Kalar':(-94.57,39.09),'Dorelo':(-94.83,39.75),'Tarno':(-93.40,39.20),
'Neselo':(-92.20,38.56),'Boskawha':(-91.77,37.95),'Brëmell':(-92.33,38.97),'Zilato':(-91.50,39.70),'Kaleto':(-94.50,37.10),'Mireto':(-94.33,38.15),
'Torelo':(-93.29,37.21),'Boskweg':(-93.22,36.66),'Blunwakh':(-89.57,37.30),'Zirono':(-90.20,37.90),'Vako':(-90.40,36.76),'Akkerwakh':(-91.85,36.75)}
AREA={'Kalar':260000,'Ponun':220000,'Torelo':120000,'Neselo':95000}
P_,I_='ind','corp'
ACT={'Kalar':[('Puerto fluvial de Kalar',P_,40,22,True),('Centro financiero de Kalar',I_,30,22,False),('Casa textil Mussert','lm',12,9,False),('Kalartagwenhuis','lm',10,8,False)],
'Dorelo':[('Puerto fluvial de Dorelo',P_,30,18,True),('Heerd','lm',14,10,False)],
'Tarno':[('Puerto fluvial de Tarno',P_,30,18,True),('Central nuclear de Tarno',P_,34,28,True)],
'Neselo':[('Puerto fluvial de Neselo',P_,28,18,True),('Sluup','lm',10,8,False),('Aserraderos de Neselo',P_,30,22,False)],
'Boskawha':[('Aserraderos de Boskawha',P_,30,22,False),('Fábricas de Boskawha',P_,36,24,False),('Binaregu','lm',14,11,False)],
'Brëmell':[('Planta automotriz de Brëmell',P_,44,30,False),('Astillero de barcazas de Brëmell',P_,28,18,True)],
'Zilato':[('Planta automotriz de Zilato',P_,40,28,False),('Puerto fluvial de Zilato',P_,28,18,True)],
'Ponun':[('Planta aeronáutica de Ponun',P_,48,32,False),('Fábrica de motores de Ponun',P_,36,24,False),('Puerto fluvial de Ponun',P_,34,20,True)],
'Doolgota':[('Planta aeronáutica de Doolgota',P_,44,30,False),('Puerto fluvial de Doolgota',P_,28,18,True)],
'Kaleto':[('Planta farmacéutica de Kaleto',P_,36,26,False),('Fábrica textil de Kaleto',P_,32,22,False),('Centro médico de Kaleto',I_,26,20,False)],
'Mireto':[('Planta farmacéutica de Mireto',P_,30,22,False),('Fábrica textil de Mireto',P_,30,20,False)],
'Torelo':[('Zona de ocio de Torelo',I_,34,26,False),('Materiales de construcción de Torelo',P_,32,22,False)],
'Boskweg':[('Zona de ocio de Boskweg',I_,32,24,False)],
'Blunwakh':[('Silos de grano de Blunwakh',P_,34,22,True),('Mayoristas agrícolas de Blunwakh',P_,32,22,False)],
'Zirono':[('Silos de grano de Zirono',P_,30,20,False),('Planta de alimentos de Zirono',P_,32,22,False)],
'Vako':[('Centro de datos de Vako',I_,30,22,False),('Telares de Vako',P_,24,16,False),('Mercado artesanal de Vako',I_,20,14,False)],
'Akkerwakh':[('Telares de Akkerwakh',P_,24,16,False),('Mercado artesanal de Akkerwakh',I_,20,14,False)]}
