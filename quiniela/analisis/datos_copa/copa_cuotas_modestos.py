"""Copa del Rey 24-25 y 25-26 (OddsPortal, media de casas): modesto en casa ante favorito claro (cuota visitante <= 1,75).
Resultado a 90' (prórroga o penaltis = X). Leído el 1/12/2026 con Firecrawl."""
D=[("Extremadura-Sevilla 25",7.25,5.25,1.41,"2"),("Sant Andreu-Celta 25",6.5,4.75,1.46,"X"),("Cartagena-Valencia 25",6,3.9,1.60,"X"),
("Baleares-Espanyol 25",7,4.75,1.43,"1"),("Avila-Rayo 25",7.25,5,1.42,"X"),("Antoniano-Villarreal 25",15,7,1.20,"X"),("Torrent-Betis 25",23,12,1.09,"2"),
("Cieza-Levante 25",7,4.6,1.46,"2"),("Quintanar-Elche 25",7.75,4.6,1.42,"X"),("Reus-R.Sociedad 25",11,5.75,1.30,"2"),("Guadalajara-Barcelona 25",31,17,1.06,"2"),
("Eldense-R.Sociedad 25",8,4.6,1.42,"2"),("Talavera-R.Madrid 25",17,10,1.14,"2"),("Baleares-Atletico 25",11,7,1.17,"2"),("Murcia-Betis 25",7,4.75,1.43,"2"),
("Ourense-Athletic 25",6.5,4.2,1.51,"X"),("Racing-Villarreal 25",5.75,5,1.49,"1"),("Cultural-Athletic 26",6,4,1.55,"X"),("Deportivo-Atletico 26",7.75,5.5,1.36,"2"),
("Albacete-R.Madrid 26",9,6.5,1.30,"1"),("Racing-Barcelona 26",11,8.5,1.20,"2"),
("Minera-R.Madrid 25",26,13,1.08,"2"),("Ponferradina-R.Sociedad 25",9.75,5,1.34,"2"),("Logrones-Athletic 25",12,5.5,1.29,"X"),("Marbella-Atletico 25",18.5,9,1.14,"2"),
("Barbastro-Barcelona 25",26,12,1.09,"2"),("Huesca-Betis 25",5.75,3.7,1.63,"2"),("Ourense-Valencia 25",5.5,3.6,1.65,"2"),("Minera-Alaves 24",11,5.5,1.29,"X"),
("Conquense-R.Sociedad 24",15,7.5,1.22,"X"),("Olot-Sevilla 24",10,5.5,1.31,"2"),("Ceuta-Osasuna 24",5,4.1,1.67,"2"),("Cacereno-Atletico 24",23,12,1.09,"2"),
("Orihuela-Getafe 24",7,4,1.53,"X"),("Estepona-Leganes 24",6,3.3,1.75,"X"),("Logrones-Girona 24",8,5,1.37,"X"),("Pontevedra-Villarreal 24",9,5.5,1.33,"1"),
("Ejea-Valencia 24",17,5.5,1.27,"2")]
def imp(a,b,c):
    s=1/a+1/b+1/c; return [1/a/s,1/b/s,1/c/s]
for nombre,lo,hi in [("todos",0,9),("fav >= 80 %",.80,1),("fav 65-80 %",.65,.80),("fav < 65 %",0,.65)]:
    rows=[(imp(a,b,c),r) for _,a,b,c,r in D if lo<=imp(a,b,c)[2]<hi]
    n=len(rows)
    if not n: continue
    e=[sum(p[i] for p,_ in rows)/n for i in range(3)]
    o=[sum(r==s for _,r in rows)/n for s in "1X2"]
    print(f"{nombre:12} n={n:2}  casas 1/X/2 {e[0]:.0%}/{e[1]:.0%}/{e[2]:.0%}   real {o[0]:.0%}/{o[1]:.0%}/{o[2]:.0%}")
