"""Downloads the one file this repository does not contain: monthly American share prices, dividends, consumer prices
and ten-year bond yields, compiled by Robert J. Shiller (https://shillerdata.com/).
The original states no exact licence, so it is fetched from a public copy and not republished here.
The address points to a fixed version, and the checksum makes sure that you get the same numbers as the book."""
import hashlib,os,urllib.request
URL='https://raw.githubusercontent.com/datasets/s-and-p-500/e047b638c47206bc4edddc1c52be1c94d6e6baf1/data/data.csv'
SHA='fbc16004c823bea62372940ca733ead0a84a1f24d8a55862ef059f63551ecf1d'
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'data','sp500_shiller_monthly.csv')
def same(b): return hashlib.sha256(b).hexdigest()==SHA
def main():
    if os.path.exists(OUT) and same(open(OUT,'rb').read()): print('shares data: already here'); return
    b=urllib.request.urlopen(URL,timeout=60).read()
    if not same(b): raise SystemExit('The downloaded file is not the one the book used. Nothing was saved.')
    open(OUT,'wb').write(b); print('shares data: downloaded and checked')
if __name__=='__main__': main()
