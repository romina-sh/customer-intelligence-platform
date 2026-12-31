const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert');
const elements={};
const document={getElementById:id=>elements[id]??={value:''},querySelectorAll:()=>[]};
const code=fs.readFileSync('index.html','utf8').split('<script>')[1].split('</script>')[0];
vm.runInNewContext(code+";get('start').value=months[0];get('group').value='All';render();assert.equal(rows.length,data.rows.length);get('group').value='Returning';get('start').value=months.at(-1);render();assert.equal(rows.length,1);assert.equal(rows[0].segment,'Returning');",{document,assert});
