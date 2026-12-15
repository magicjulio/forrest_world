// Forest exports can contain delimiters, line breaks and escaped quotes inside notes.
function rows(source,delimiter){
  const result=[]
  let fields=[],field='',quoted=false
  for(let i=0;i<source.length;i++){
    const c=source[i]
    if(c==='"'){
      if(quoted && source[i+1]==='"'){field+='"';i++}
      else quoted=!quoted
    }else if(!quoted && (c===delimiter||c==='\r'||c==='\n')){
      fields.push(field.trim());field=''
      if(c!==delimiter){
        if(fields.some(Boolean))result.push(fields)
        fields=[]
        if(c==='\r'&&source[i+1]==='\n')i++
      }
    }else field+=c
  }
  if(quoted)throw Error('Die CSV enthält ein nicht geschlossenes Anführungszeichen.')
  if(field||fields.length)result.push([...fields,field.trim()])
  return result
}
export function readCSV(text,models){
  const source=text.replace(/^\uFEFF/,'').trim()
  const header=source.split(/[\r\n]/,1)[0]
  const delim=[',',';','\t'].find(d=>rows(header,d)[0]?.includes('Tree Type'))
  if(!delim)throw Error('Die Spalte „Tree Type“ fehlt.')
  const [keys,...lines]=rows(source,delim)
  const index=keys.indexOf('Tree Type'),counts=new Map()
  let total=0
  for(const line of lines){
    const type=line[index]
    if(!type)continue
    total++
    if(models.includes(type))counts.set(type,1+(counts.get(type)||0))
  }
  if(!counts.size)throw Error('Keine Baumart mit passendem GLB-Modell gefunden.')
  return {counts,total}
}
