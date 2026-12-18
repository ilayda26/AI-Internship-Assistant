import { useState } from 'react'
import { downloadFile, safeUrl } from './api'

import { useResource, useAction } from './hooks'

import {
  Heading, Panel, Field, Notice, Load,
  Empty, Tags, MatchSummary, EvidenceStatus,
  EvidenceMap, JobCard, ExternalLink
} from './components'

function Stat({ label, value, icon, note }) {
  return <article className="stat-card"><div className="stat-top"><span className="stat-icon">{icon}</span><span className="stat-caption">{label}</span></div><h2>{value}</h2><p>{note}</p></article>
}

export function Dashboard({ api, user, navigate, openJob }) {
  const recommendations = useResource(api, '/matching/recommendations?limit=100')
  const evidence = useResource(api, '/auth/me/skill-evidence-map')
  const applications = useResource(api, '/applications')
  const stats = evidence.data
  return <>
    <section className="welcome-section"><div><h1>Welcome back, {user.profile?.full_name?.split(' ')[0] || 'student'}!</h1><p className="welcome-description">Discover opportunities and build a stronger profile.</p></div><button className="primary-button" onClick={() => navigate('opportunities')}>Explore Opportunities →</button></section>
    <section className="career-prompt-section"><div><h2>Make your skills count.</h2><p>Support your skills with projects, certificates or GitHub links. Your evidence helps explain each match.</p>{stats && <div className="coverage"><span>{stats.evidence_coverage}% evidence coverage</span><progress value={stats.evidence_coverage} max="100"/></div>}</div><button className="primary-button" onClick={() => navigate('evidence')}>Manage skill evidence →</button></section>
    <div className="stats-grid">
      <Stat label="OPPORTUNITIES" value={recommendations.data?.length ?? '—'} icon="✧" note="Recommended opportunities"/>
      <Stat label="APPLICATIONS" value={applications.data?.filter(a => ['applied','submitted','under review','interview','offer received'].includes(a.status)).length ?? '—'} icon="▤" note="Active applications"/>
      <Stat label="SKILLS" value={stats ? `${stats.skills_with_evidence}/${stats.total_skills}` : '—'} icon="✓" note="Skills with supporting evidence"/>
    </div>
    <Notice error={applications.error}/>
    <section className="evidence-section panel"><div className="section-heading"><div><h2>Skill Evidence</h2><p>See how your experience supports your skills.</p></div><button className="text-button" onClick={() => navigate('evidence')}>View all →</button></div>
      <Load resource={evidence}>{map => map.skills.length ? <div className="skill-list">{map.skills.slice(0, 5).map(skill => <div className="skill-row" key={skill.skill_id}><div className="skill-symbol">{skill.name[0]}</div><div className="skill-details"><strong>{skill.name}</strong><span>{skill.evidence[0]?.title || 'Listed in your profile'}</span></div><EvidenceStatus status={skill.status}/></div>)}</div> : <Empty>Add your first skill to get started.</Empty>}</Load>
    </section>
    <section className="jobs-section panel"><div className="section-heading"><div><h2>Recommended for you</h2><p>Explore opportunities and understand why they match.</p></div><button className="text-button" onClick={() => navigate('opportunities')}>View all →</button></div>
      <Load resource={recommendations}>{rows => rows.length ? <div className="opportunity-list">{rows.slice(0, 4).map(({opportunity,match}) => <JobCard key={opportunity.id} job={opportunity} match={match} onView={() => openJob(opportunity.id,'dashboard')}/>)}</div> : <Empty>No opportunities published yet.</Empty>}</Load>
    </section>
  </>
}

export function Opportunities({ api, openJob }) {
  const jobs = useResource(api, '/opportunities')
  const matches = useResource(api, '/matching/recommendations?limit=100')
  const applications = useResource(api, '/applications')
  const [search,setSearch] = useState('')
  const [location,setLocation] = useState('')
  const [type,setType] = useState('')
  const [workplace,setWorkplace] = useState('')
  const [sort,setSort] = useState('match')
  const action = useAction()
  const matchMap = new Map((matches.data || []).map(row => [row.opportunity.id,row.match]))
  const appMap = new Map((applications.data || []).map(row => [row.opportunity_id,row]))
  const locations = [...new Set((jobs.data || []).map(job => job.location).filter(Boolean))].sort()
  const rows = (jobs.data || []).filter(job => {
    const haystack = [job.title, job.company_name, ...job.skills.map(s => s.name)].join(' ').toLowerCase()
    return haystack.includes(search.trim().toLowerCase()) && (!location || job.location === location) && (!type || job.employment_type === type) && (!workplace || job.workplace_type === workplace)
  }).sort((a,b) => sort === 'match' ? (matchMap.get(b.id)?.score ?? -1) - (matchMap.get(a.id)?.score ?? -1) : new Date(b.created_at) - new Date(a.created_at))

  async function save(job) {
    const existing = appMap.get(job.id)
    if (existing && existing.status !== 'saved') return
    await action.run(async () => {
      if (existing) await api(`/applications/${existing.id}`,{method:'DELETE'})
      else await api(`/applications/${job.id}`,{method:'POST',body:{status:'saved'}})
      applications.refresh()
    })
  }
  return <div className="find-page">
    <Heading title="Find Opportunities" description="Discover roles that align with your skills and ambitions."/>
    <label className="opportunity-search"><span aria-hidden="true">⌕</span><input aria-label="Search opportunities" placeholder="Search job title, company or skill..." value={search} onChange={e=>setSearch(e.target.value)}/></label>
    <div className="filter-panel">
      <Field label="Location"><select value={location} onChange={e=>setLocation(e.target.value)}><option value="">All locations</option>{locations.map(l=><option key={l}>{l}</option>)}</select></Field>
      <Field label="Job type"><select value={type} onChange={e=>setType(e.target.value)}><option value="">All types</option><option>Internship</option><option>Entry-level</option></select></Field>
      <Field label="Workplace"><select value={workplace} onChange={e=>setWorkplace(e.target.value)}><option value="">All workplaces</option><option>Remote</option><option>Hybrid</option><option>On-site</option></select></Field>
    </div>
    <div className="results-heading"><div><h2>Available opportunities</h2><p>{jobs.loading ? 'Loading...' : `${rows.length} opportunities found`}</p></div><select aria-label="Sort opportunities" value={sort} onChange={e=>setSort(e.target.value)}><option value="match">Best match</option><option value="newest">Newest</option></select></div>
    <Notice error={action.error || matches.error || applications.error}/>
    <Load resource={jobs}>{()=>rows.length ? <div className="find-job-list">{rows.map(job => <JobCard key={job.id} card job={job} match={matchMap.get(job.id)} saved={appMap.get(job.id)?.status==='saved'} busy={action.busy || applications.loading || Boolean(applications.error)} onSave={!appMap.has(job.id) || appMap.get(job.id)?.status==='saved' ? ()=>save(job) : undefined} onView={()=>openJob(job.id)}/>)}</div> : <Empty>No opportunities found. Try changing your filters.</Empty>}</Load>
  </div>
}

export function JobDetails({ api, jobId, navigate, onBack }) {
  const job = useResource(api,`/opportunities/${jobId}`)
  const match = useResource(api,`/matching/${jobId}`)
  const apps = useResource(api,'/applications')
  const cv = useResource(api,'/cv/content')
  const [cvSource,setCvSource] = useState('')
  const [allowAI,setAllowAI] = useState(false)
  const [guidance,setGuidance] = useState(null)
  const action = useAction()
  const aiAction = useAction()

  async function track(status) {
    const listing = job.data
    const existing = (apps.data || []).find(a=>a.opportunity_id===jobId)
    if (!listing) return
    const body = {status}
    if (status==='applied' && listing.application_method==='internal') {
      if (!cvSource) return
      body.cv_source = cvSource
    }
    await action.run(async()=>{
      if (existing && status==='applied') await api(`/applications/${existing.id}/submit`,{method:'POST',body})
      else if (existing) await api(`/applications/${existing.id}`,{method:'PATCH',body:{status}})
      else await api(`/applications/${jobId}`,{method:'POST',body})
      apps.refresh()
    },status==='applied'?'Application recorded.':'Opportunity saved.')
  }

  async function getGuidance() {
    setGuidance(null)
    const result = await aiAction.run(()=>api(`/matching/${jobId}/ai-guidance?allow_external_ai=${allowAI}`,{method:'POST'}))
    if(result) setGuidance(result)
  }
  return <>
    <button className="text-button back" onClick={onBack}>← Back</button>
    <Load resource={job}>{listing=>{
      const existing = (apps.data || []).find(a=>a.opportunity_id===listing.id)
      const canApply = !existing || ['saved','planned'].includes(existing.status)
      return <>
        <Heading title={listing.title} description={[listing.company_name,listing.location].filter(Boolean).join(' · ')}/>
        <Panel><div className="job-detail-header"><Tags job={listing}/><Load resource={match}>{value=><MatchSummary match={value}/>}</Load></div><p className="hint">Source: {listing.source_type==='external'?'Manually added external listing':'Company listing'} · {listing.application_method==='external'?'External application':'Platform application'}{listing.deadline && ` · Deadline: ${listing.deadline}`}</p><h2>About this opportunity</h2><p className="long-text">{listing.description}</p></Panel>
        <Panel title="Your match"><Load resource={match}>{value=><><p>{value.explanation}</p><p className="hint">{value.disclaimer}</p><div className="match-metrics"><div><strong>{value.required_coverage ?? '—'}{value.required_coverage!==null?'%':''}</strong><span>Required skill alignment</span></div><div><strong>{value.preferred_coverage ?? '—'}{value.preferred_coverage!==null?'%':''}</strong><span>Preferred skill alignment</span></div><div><strong>{value.text_similarity}%</strong><span>Text similarity</span></div></div><EvidenceMap items={value.evidence_map}/><button className="outline-button" onClick={()=>navigate('simulator')}>Try skill simulator →</button></>}</Load></Panel>
        <Panel title="AI career guidance"><p className="hint">Get match explanations, skill-gap advice and CV suggestions. External services receive only skill names and matching status. Use synthetic profiles for prototype tests.</p><label className="checkbox-label"><input type="checkbox" checked={allowAI} onChange={e=>setAllowAI(e.target.checked)}/>Allow external AI processing of the skill summary</label><button className="primary-button" disabled={aiAction.busy || match.loading} onClick={getGuidance}>{aiAction.busy?'Generating guidance...':'Generate guidance'}</button><Notice error={aiAction.error}/>{guidance && <div className="guidance"><span className="skill-status supported">Source: {guidance.provider}{guidance.model ? ` · ${guidance.model}`:''}</span><p className="long-text">
          {guidance.guidance
            .split(/(\*\*[^*\n]+\*\*)/g)
            .map((part, index) =>
              part.startsWith('**') && part.endsWith('**')
                ? <strong key={index}>{part.slice(2, -2)}</strong>
                : part
            )}
        </p><p className="hint">Suggestions are advisory. Review them before editing your CV.</p></div>}</Panel>
        <Panel title="Application"><Notice error={action.error || apps.error} message={action.message}/>
          {existing && <p>Current status: <strong>{existing.status}</strong></p>}
          {canApply && listing.application_method==='external' && <><p>Apply on the original website. CareerPath does not submit your application there.</p><ExternalLink url={listing.application_url} className="outline-button">Open application website ↗</ExternalLink><button className="primary-button" disabled={action.busy||apps.loading||Boolean(apps.error)||!safeUrl(listing.application_url)} onClick={()=>track('applied')}>I have applied externally</button></>}
          {canApply && listing.application_method==='internal' && <Load resource={cv}>{value=><><Field label="Select CV"><select value={cvSource} onChange={e=>setCvSource(e.target.value)}><option value="">Choose your CV</option>{value.is_saved&&<option value="generated">Generated CV</option>}{value.has_uploaded_pdf&&<option value="uploaded">Uploaded PDF</option>}</select></Field>{!value.is_saved&&!value.has_uploaded_pdf&&<p className="hint">First create or upload a CV in My CV & Profile.</p>}<div className="actions"><button className="primary-button" disabled={!cvSource||action.busy||apps.loading||Boolean(apps.error)} onClick={()=>track('applied')}>Submit application</button><button className="outline-button" onClick={()=>navigate('profile')}>Manage CV</button></div></>}</Load>}
          {!existing && <button className="text-button" disabled={action.busy||apps.loading||Boolean(apps.error)} onClick={()=>track('saved')}>Save for later</button>}
          {existing && <button className="text-button" onClick={()=>navigate('applications')}>View my applications →</button>}
        </Panel>
      </>
    }}</Load>
  </>
}

const tracking = ['saved','planned']
const externalStatuses = ['applied','under review','interview','rejected','offer received','withdrawn']
function ApplicationCard({ api, item, refresh, openJob }) {
  const [notes,setNotes] = useState(item.notes || '')
  const [status,setStatus] = useState(item.status)
  const action = useAction()
  const isTracking = tracking.includes(item.status)
  const options = isTracking ? tracking : item.application_type==='external' ? externalStatuses : ['applied','submitted','under review','interview','offer received'].includes(item.status) ? [item.status,'withdrawn'] : [item.status]
  async function update(e) {
    e.preventDefault()
    await action.run(async()=>{await api(`/applications/${item.id}`,{method:'PATCH',body:{notes,...(status!==item.status ? {status} : {})}});refresh()},'Saved.')
  }
  return <article className="panel application-card"><div className="section-heading"><div><h2>{item.opportunity.title}</h2><p>{item.opportunity.company_name} · {item.application_type}</p></div><span className="skill-status reported">{item.status}</span></div><form onSubmit={update}><Field label="Status"><select value={status} onChange={e=>setStatus(e.target.value)}>{[...new Set(options)].map(s=><option key={s}>{s}</option>)}</select></Field><Field label="Private notes"><textarea rows="2" value={notes} maxLength={3000} onChange={e=>setNotes(e.target.value)}/></Field><Notice error={action.error} message={action.message}/><div className="actions"><button className="primary-button" disabled={action.busy}>Save changes</button>{item.opportunity.is_active && <button type="button" className="outline-button" onClick={()=>openJob(item.opportunity_id,'applications')}>{isTracking?'Continue application':'View opportunity'}</button>}{isTracking && <button type="button" className="danger-button" disabled={action.busy} onClick={()=>{if(window.confirm('Remove this saved opportunity?'))action.run(async()=>{await api(`/applications/${item.id}`,{method:'DELETE'});refresh()})}}>Remove</button>}</div></form></article>
}

export function Applications({api,openJob}) {
  const resource = useResource(api,'/applications')
  const [filter,setFilter] = useState('')
  return <><Heading title="My Applications" description="Track saved opportunities and application progress."/><div className="filter-panel single"><Field label="Filter status"><select value={filter} onChange={e=>setFilter(e.target.value)}><option value="">All statuses</option>{[...new Set([...(resource.data||[]).map(a=>a.status)])].map(s=><option key={s}>{s}</option>)}</select></Field></div><Load resource={resource}>{items=>{const rows=items.filter(a=>!filter||a.status===filter);return rows.length?<div className="card-list">{rows.map(item=><ApplicationCard key={item.id} api={api} item={item} refresh={resource.refresh} openJob={openJob}/>)}</div>:<Empty>No applications for this status.</Empty>}}</Load></>
}

function ProfileForm({api,profile,onSaved}) {
  const [form,setForm] = useState({full_name:profile.full_name||'',university:profile.university||'',degree_program:profile.degree_program||'',graduation_year:profile.graduation_year||'',bio:profile.bio||''})
  const action=useAction()
  const change=(k,v)=>setForm(f=>({...f,[k]:v}))
  return <Panel title="Personal profile"><form onSubmit={e=>{e.preventDefault();action.run(async()=>{await api('/auth/me',{method:'PATCH',body:{...form,graduation_year:form.graduation_year?Number(form.graduation_year):null}});onSaved()},'Profile saved.')}}><div className="form-grid">
    <Field label="Full name" required value={form.full_name} maxLength={150} onChange={e=>change('full_name',e.target.value)}/>
    <Field label="University" value={form.university} maxLength={200} onChange={e=>change('university',e.target.value)}/>
    <Field label="Degree program" value={form.degree_program} maxLength={150} onChange={e=>change('degree_program',e.target.value)}/>
    <Field label="Graduation year" type="number" min="1900" max="2100" value={form.graduation_year} onChange={e=>change('graduation_year',e.target.value)}/>
    </div><Field label="Bio"><textarea rows="4" value={form.bio} onChange={e=>change('bio',e.target.value)}/></Field><Notice error={action.error} message={action.message}/><button className="primary-button" disabled={action.busy}>Save profile</button></form></Panel>
}

function CVForm({api,initial,refresh}) {
  const [form,setForm] = useState(initial.content)
  const [file,setFile] = useState(null)
  const action=useAction()
  const change=(k,v)=>setForm(f=>({...f,[k]:v}))
  function download(path,name,body) { action.run(async()=>downloadFile(await api(path,{method:body?'POST':'GET',body,blob:true}),name)) }
  return <>
    <Panel title="CV builder"><p className="hint">Start with your profile information, edit the content, choose a template and save it before applying.</p><form onSubmit={e=>{e.preventDefault();action.run(async()=>{await api('/cv/content',{method:'PUT',body:form});refresh()},'CV saved.')}}><div className="form-grid"><Field label="Full name" required value={form.full_name} onChange={e=>change('full_name',e.target.value)}/><Field label="Email" type="email" required value={form.email} onChange={e=>change('email',e.target.value)}/></div>
      {['summary','education','skills','experience','projects'].map(k=><Field key={k} label={k[0].toUpperCase()+k.slice(1)}><textarea rows={k==='experience'||k==='projects'?4:3} maxLength={k==='experience'||k==='projects'?4500:2500} value={form[k]} onChange={e=>change(k,e.target.value)}/></Field>)}
      <Field label="Template"><select value={form.template} onChange={e=>change('template',e.target.value)}><option value="classic">Classic</option><option value="modern">Modern</option></select></Field>
      <div className="cv-preview"><h2>{form.full_name}</h2><p>{form.email}</p>{['summary','education','skills','experience','projects'].filter(k=>form[k]).map(k=><div key={k}><h3>{k[0].toUpperCase()+k.slice(1)}</h3><p className="long-text">{form[k]}</p></div>)}</div>
      <Notice error={action.error} message={action.message}/><div className="actions"><button className="primary-button" disabled={action.busy}>Save CV</button><button type="button" className="outline-button" disabled={action.busy} onClick={()=>download('/cv/preview','CareerPath-CV-preview.pdf',form)}>Download current PDF</button></div></form>
    </Panel>
    <Panel title="Upload an existing CV"><p className="hint">PDF only, up to 5 MB. Uploaded files are not automatically parsed.</p>
      <form onSubmit={e=>{e.preventDefault();if(!file)return;action.run(async()=>{const body=new FormData();body.append('file',file);await api('/cv/upload',{method:'POST',body});refresh()},'CV uploaded.')}}><Field label="PDF file"><input required type="file" accept="application/pdf,.pdf" onChange={e=>setFile(e.target.files[0]||null)}/></Field><div className="actions"><button className="primary-button" disabled={!file||action.busy}>Upload PDF</button>{initial.has_uploaded_pdf&&<><button className="outline-button" type="button" onClick={()=>download('/cv/uploaded','uploaded-cv.pdf')}>Download uploaded CV</button><button className="danger-button" type="button" onClick={()=>{if(window.confirm('Remove your uploaded CV? Previously submitted copies are retained.'))action.run(async()=>{await api('/cv/uploaded',{method:'DELETE'});refresh()})}}>Delete uploaded CV</button></>}</div></form>{initial.has_uploaded_pdf&&<p className="hint">An uploaded PDF is available.</p>}
    </Panel>
  </>
}

export function ProfileCV({api,onProfileSaved}) {
  const profile=useResource(api,'/auth/me')
  const cv=useResource(api,'/cv/content')
  return <><Heading title="My CV & Profile" description="Keep your career details and application documents up to date."/><Load resource={profile}>{data=><ProfileForm api={api} profile={data.profile} onSaved={()=>{profile.refresh();onProfileSaved()}}/>}</Load><Load resource={cv}>{data=><CVForm api={api} initial={data} refresh={cv.refresh}/>}</Load></>
}

const levels=['Beginner','Intermediate','Advanced']
function SkillEditor({api,skill,refresh}) {
  const [level,setLevel]=useState(skill.proficiency_level||'Beginner')
  const [show,setShow]=useState(false)
  const [form,setForm]=useState({evidence_type:'Project',title:'',description:'',evidence_url:''})
  const action=useAction()
  const path=`/auth/me/skills/${skill.skill_id}`
  const change=(k,v)=>setForm(f=>({...f,[k]:v}))
  function perform(method,url,body,message) {return action.run(async()=>{await api(url,{method,body});refresh()},message)}
  return <Panel className="skill-editor"><div className="skill-row"><div className="skill-symbol">{skill.name[0]}</div><div className="skill-details"><strong>{skill.name}</strong><span>{skill.category||'Skill'}</span></div><EvidenceStatus status={skill.status}/></div>
    <div className="actions"><Field label="Proficiency"><select value={level} onChange={e=>setLevel(e.target.value)}>{levels.map(l=><option key={l}>{l}</option>)}</select></Field><button className="outline-button" disabled={action.busy} onClick={()=>perform('PATCH',path,{proficiency_level:level},'Skill updated.')}>Update level</button><button className="outline-button" onClick={()=>setShow(s=>!s)}>{show?'Cancel':'Add evidence'}</button><button className="danger-button" disabled={action.busy} onClick={()=>{if(window.confirm('Remove this skill and its evidence?'))perform('DELETE',path)}}>Remove skill</button></div>
    {skill.evidence.map(item=><div className="evidence-detail row-between" key={item.id}><div><strong>{item.title}</strong><p>{item.evidence_type}{item.description&&` · ${item.description}`}</p><ExternalLink className="text-button" url={item.evidence_url}>View evidence ↗</ExternalLink></div><button className="danger-button" disabled={action.busy} onClick={()=>{if(window.confirm('Remove this evidence?'))perform('DELETE',`${path}/evidence/${item.id}`)}}>Remove</button></div>)}
    {show&&<form className="nested-form" onSubmit={e=>{e.preventDefault();perform('POST',`${path}/evidence`,{...form,evidence_url:form.evidence_url||null,description:form.description||null},'Evidence added.')}}><div className="form-grid"><Field label="Evidence type"><select value={form.evidence_type} onChange={e=>change('evidence_type',e.target.value)}>{['Project','Certificate','GitHub'].map(t=><option key={t}>{t}</option>)}</select></Field><Field label="Title" value={form.title} required maxLength={200} onChange={e=>change('title',e.target.value)}/></div><Field label="Description"><textarea rows="3" value={form.description} onChange={e=>change('description',e.target.value)}/></Field><Field label="Evidence link (optional)" type="url" value={form.evidence_url} onChange={e=>change('evidence_url',e.target.value)}/><button className="primary-button" disabled={action.busy}>Save evidence</button></form>}
    <Notice error={action.error} message={action.message}/>
  </Panel>
}

export function SkillEvidence({api}) {
  const catalog=useResource(api,'/auth/skills')
  const resource=useResource(api,'/auth/me/skill-evidence-map')
  const [selected,setSelected]=useState('')
  const [level,setLevel]=useState('Beginner')
  const action=useAction()
  const added=new Set((resource.data?.skills||[]).map(s=>s.skill_id))
  return <><Heading title="Skill Evidence" description="Connect your skills with relevant examples and experience."/><Panel title="Add a skill"><Load resource={catalog}>{items=><form onSubmit={e=>{e.preventDefault();action.run(async()=>{await api('/auth/me/skills',{method:'POST',body:{skill_id:Number(selected),proficiency_level:level}});setSelected('');resource.refresh()},'Skill added.')}}><div className="form-grid"><Field label="Skill"><select required value={selected} onChange={e=>setSelected(e.target.value)}><option value="">Select a skill</option>{items.filter(s=>!added.has(s.id)).map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></Field><Field label="Proficiency"><select value={level} onChange={e=>setLevel(e.target.value)}>{levels.map(l=><option key={l}>{l}</option>)}</select></Field></div><button className="primary-button" disabled={!selected||action.busy||resource.loading}>Add skill</button><Notice error={action.error} message={action.message}/></form>}</Load></Panel>
    <Load resource={resource}>{map=><><p className="hint section-space">{map.skills_with_evidence} of {map.total_skills} skills have supporting evidence. This is not independent verification of expertise.</p>{map.skills.length?map.skills.map(skill=><SkillEditor key={skill.skill_id} api={api} skill={skill} refresh={resource.refresh}/>):<Empty>No skills added yet.</Empty>}</>}</Load></>
}

export function Simulator({api,initialJobId}) {
  const jobs=useResource(api,'/opportunities')
  const [jobId,setJobId]=useState(initialJobId?String(initialJobId):'')
  const [selected,setSelected]=useState([])
  const [result,setResult]=useState(null)
  const match=useResource(api,jobId?`/matching/${jobId}`:null)
  const action=useAction()
  async function simulate() {
    const value=await action.run(()=>api(`/matching/${jobId}/simulate`,{method:'POST',body:{skill_ids:selected}}))
    if(value)setResult(value)
  }
  return <><Heading title="Skill Simulator" description="Explore how a hypothetical skill change affects the match assessment."/><Panel title="Choose an opportunity"><Load resource={jobs}>{items=><Field label="Opportunity"><select value={jobId} onChange={e=>{setJobId(e.target.value);setSelected([]);setResult(null)}}><option value="">Select an opportunity</option>{items.map(j=><option key={j.id} value={j.id}>{j.title} — {j.company_name}</option>)}</select></Field>}</Load></Panel>
    {jobId&&<Load resource={match}>{value=><Panel title="Try additional skills"><p>Current profile match: <strong>{value.score}%</strong></p><p className="hint">Choose from missing profile information for this opportunity.</p>{value.evidence_map.filter(s=>s.status==='missing_information').length?value.evidence_map.filter(s=>s.status==='missing_information').map(s=><label className="checkbox-label" key={s.skill_id}><input type="checkbox" checked={selected.includes(s.skill_id)} onChange={e=>{setSelected(current=>e.target.checked?[...current,s.skill_id]:current.filter(x=>x!==s.skill_id));setResult(null)}}/>{s.name} ({s.is_required?'Required':'Preferred'})</label>):<Empty>No missing listed skills to simulate.</Empty>}<button className="primary-button" disabled={!selected.length||action.busy} onClick={simulate}>Simulate match</button><Notice error={action.error}/></Panel>}</Load>}
    {result&&<Panel title="Scenario results"><div className="match-metrics"><div><strong>{result.before.score}%</strong><span>Before</span></div><div><strong>{result.after.score}%</strong><span>After</span></div><div><strong>{result.score_change>=0?'+':''}{result.score_change}</strong><span>Percentage-point change</span></div></div><p>Hypothetical skills: {result.hypothetical_skills.join(', ')||'None'}</p><p className="hint">Your actual profile has not changed. This is not a prediction of hiring chances.</p><EvidenceMap items={result.after.evidence_map}/></Panel>}
  </>
}
