"""Compares the main figures printed in the book with the results on this computer. Run after the tests."""
import csv,json,os
H=os.path.dirname(os.path.abspath(__file__)); O=os.path.join(H,'results','')
J=lambda n:json.load(open(O+n+'.json',encoding='utf-8'))
S,X,N,V,B,W=J('summary'),J('summary_extra'),J('summary_new'),J('summary_review'),J('summary_books'),J('summary_more')
pc=lambda v:round(v*100)
sh=lambda v,n:round(100*round(v*n)/n)      # the stored share has three decimals; go back to whole cases before rounding
L=[('all','countries in the sample',117,S['sample']),
 ('1','countries, 2005 to 2025',101,S['saver_2005']['n']),
 ('1','of them, dollar notes kept up with prices',8,round(S['saver_2005']['keeps_up_all']['dollars']*S['saver_2005']['n'])),
 ('1','middle saver in dollar notes, % kept',84,pc(S['saver_2005']['median_all']['dollars'])),
 ('1','middle saver in a dollar deposit, % kept',99,pc(S['saver_2005']['median_all']['dollar_deposit'])),
 ('2','deposits beat prices, % of single years',59,pc(1-S['deposits']['below_prices'])),
 ('2','deposits kept up over 20 years from 1995, % of countries',56,pc(S['saver_1995']['keeps_up_dep']['deposit'])),
 ('3','all-dollar fund lost over a tenth, % of years',10,pc(S['fund']['fund_100']['lost_10pc'])),
 ('3','all-local fund lost over a tenth, % of years',4,pc(S['fund']['fund_0']['lost_10pc'])),
 ('3','calm / mixed / stormy countries','53/36/28','/'.join(str(X['climates'][k]) for k in('calm','mixed','stormy'))),
 ('4','cases of twenty years of saving',2503,X['mix_all']['shares']['n']),
 ('4','shares ended below what was put in, %',10,pc(X['mix_all']['shares']['lost'])),
 ('4','gold ended below what was put in, %',20,pc(X['mix_all']['gold']['lost'])),
 ('5','25 times was enough from 1995, % of countries',95,sh(S['rule_1995_30y_lag0.02']['ok25'],S['rule_1995_30y_lag0.02']['n'])),
 ('5','25 times was enough from 2000, % of countries',28,pc(S['rule_2000_25y_lag0.02']['ok25'])),
 ('5','30 times was enough from 2000, % of countries',65,pc(S['rule_2000_25y_lag0.02']['ok30'])),
 ('5','25 times was enough, % of 1,722 older cases',88,sh(S['rule_all_30y']['ok25'],S['rule_all_30y']['n'])),
 ('6','dollar lost more than in America, 2000-2012, % of countries',92,pc(S['dollar_buys_2000_2012']['worse_than_US'])),
 ('6','the same, 2000-2025',65,pc(S['dollar_buys_2000_2025']['worse_than_US'])),
 ('7','years to thirty times spending, keeping 40%, from 1990 / 1995','25-27','-'.join(str(int(v)) for v in sorted((S['years_1990_40']['median'],S['years_1995_40']['median'])))),
 ('8','early saver ahead, % of pairs',65,sh(B['early']['early_won'],B['early']['n'])),
 ('8','the same without the markdown of world shares',94,pc(B['early_no_markdown']['won'])),
 ('10','share cases / deposit cases, one year','5085/3304',f"{N['horizon']['1']['n']}/{N['horizon']['1']['dep_n']}"),
 ('11','starting years won by all at once, of all','28/41',f"{N['lump_start_years'][1]}/{N['lump_start_years'][0]}"),
 ('12','cheaper dollar loans',1391,N['loan_5y_plus4']['n_cheaper']),
 ('12','of them, still cheaper at the end, %',62,pc(N['loan_5y_plus4']['dollar_won'])),
 ('13','loans in which inflation paid the borrower, %',10,pc(B['loan_real_cost_5y']['inflation_paid'])),
 ('13','the same since 1995, %',7,pc(B['loan_real_5y_from_1995']['inflation_paid'])),
 ('3','countries that kept their label after 2010',66,W['map']['same']),
 ('3','looked stormy in 2010, half the fund in dollars: lost over a tenth, % of years',5,pc(W['fund_later']['stormy']['50'][0])),
 ('3','dollars bought after a storm, three years later, % kept',92,pc(W['after_storm']['3']['note_median'])),
 ('5','floor and share: could not pay, class of 2000, %',4,pc(W['floor']['start 30, floor 0.7, share 1/30']['class2000']['floor_broken'])),
 ('6','the dollar within a fifth of its buying power after ten years, % of cases',44,pc(W['strong_currency']['all']['within_fifth'])),
 ('8','ten years of coffee money in shares, in years of coffee',15.1,W['coffee']['shares']['median']),
 ('8','early saver ahead after fifteen years, shares, %',99,pc(W['early_real']['15 of 40, shares'][1]))]
bad=0
for ch,what,book,here in L:
    ok=book==here; bad+=not ok; print(f"{'ok ' if ok else 'NO '} ch {ch:>3}  {what}: book {book}, here {here}")
print(f'{len(L)-bad} of {len(L)} figures match the book.'); raise SystemExit(bool(bad))
