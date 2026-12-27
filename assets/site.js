// 글자 크기: 다른 글로 옮겨도 유지한다
const L=['가+','가++','가'],sz=document.getElementById('sz'),D=document.documentElement;let s=0;
try{s=+localStorage.getItem('glpa-size')||0}catch{}
const setSize=()=>{D.dataset.size=s;sz.textContent=L[s]};setSize();
sz.onclick=()=>{s=(s+1)%3;setSize();try{localStorage.setItem('glpa-size',s)}catch{}};
// 계좌번호 복사
document.querySelectorAll('[data-copy]').forEach(b=>b.onclick=async()=>{let ok=true;try{await navigator.clipboard.writeText(b.dataset.copy)}catch{const r=document.createRange();r.selectNodeContents(b.previousElementSibling);const g=getSelection();g.removeAllRanges();g.addRange(r);ok=document.execCommand('copy')}b.textContent=ok?'복사됨':'길게 눌러 복사';setTimeout(()=>b.textContent='복사',2000)});
