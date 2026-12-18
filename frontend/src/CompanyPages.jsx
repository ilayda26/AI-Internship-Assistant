import { useState } from 'react'
import { downloadFile } from './api'
import { useResource, useAction } from './hooks'

import {
  Heading, Panel, Field, Notice, Load,
  Empty, Tags, MatchSummary, EvidenceMap
} from './components'

export function CompanyDashboard({api,navigate}) {
  const company=useResource(api,'/companies/me')
  const jobs=useResource(api,'/companies/me/opportunities')
  return <><Heading title={`Welcome${company.data?.company_name ? `, ${company.data.company_name}`:''}`} description="Publish opportunities and review applications."/><Notice error={company.error}/><Load resource={jobs}>{items=><><div className="stats-grid"><div className="stat-card"><h2>{items.length}</h2><p>Total opportunities</p></div><div className="stat-card"><h2>{items.filter(j=>j.is_active).length}</h2><p>Active opportunities</p></div><div className="stat-card"><h2>{items.filter(j=>!j.is_active).length}</h2><p>Closed or expired</p></div></div><Panel title="Your opportunities"><div className="actions"><button className="primary-button" onClick={()=>navigate('jobs')}>Manage opportunities →</button><button className="outline-button" onClick={()=>navigate('company-profile')}>Edit company profile</button></div>{items.slice(0,5).map(j=><div className="skill-row" key={j.id}><div className="skill-details"><strong>{j.title}</strong><span>{j.location||'Location not specified'}</span></div><span className={`skill-status ${j.is_active?'supported':'missing'}`}>{j.is_active?'Active':'Closed'}</span></div>)}</Panel></>}</Load></>
}

function CompanyProfileForm({api,profile,onSaved}) {
  const [form,setForm]=useState({company_name:profile.company_name,description:profile.description||'',website:profile.website||'',location:profile.location||''})
  const action=useAction()
  const change=(key,value)=>setForm(f=>({...f,[key]:value}))
  return <Panel title="Company information"><form onSubmit={e=>{e.preventDefault();action.run(async()=>{await api('/companies/me',{method:'PUT',body:{...form,website:form.website||null}});onSaved()},'Company profile saved.')}}><Field label="Company name" required maxLength={200} value={form.company_name} onChange={e=>change('company_name',e.target.value)}/><Field label="Location" maxLength={150} value={form.location} onChange={e=>change('location',e.target.value)}/><Field label="Website" type="url" value={form.website} onChange={e=>change('website',e.target.value)}/><Field label="Description"><textarea rows="5" maxLength={5000} value={form.description} onChange={e=>change('description',e.target.value)}/></Field><Notice error={action.error} message={action.message}/><button className="primary-button" disabled={action.busy}>Save profile</button></form></Panel>
}

export function CompanyProfile({api,onSaved}) {
  const resource=useResource(api,'/companies/me')
  return <><Heading title="Company Profile" description="Manage information displayed to students."/><Load resource={resource}>{profile=><CompanyProfileForm api={api} profile={profile} onSaved={()=>{resource.refresh();onSaved()}}/>}</Load></>
}

function JobForm({api,catalog,job,admin,onDone,onCancel}) {
  const initial={title:job?.title||'',description:job?.description||'',location:job?.location||'',employment_type:job?.employment_type||'Internship',workplace_type:job?.workplace_type||'Hybrid',application_method:admin?'external':job?.application_method||'internal',application_url:job?.application_url||'',deadline:job?.deadline||'',skills:job?.skills?.map(s=>({skill_id:s.skill_id,is_required:s.is_required,importance:s.importance}))||[],company_name:job?.company_name||''}
  const [form,setForm]=useState(initial)
  const [skillId,setSkillId]=useState('')
  const action=useAction()
  const change=(key,value)=>setForm(f=>({...f,[key]:value}))
  const add=()=>{if(skillId&&!form.skills.some(s=>s.skill_id===Number(skillId))){change('skills',[...form.skills,{skill_id:Number(skillId),is_required:true,importance:1}]);setSkillId('')}}
  const updateSkill=(id,key,value)=>change('skills',form.skills.map(s=>s.skill_id===id?{...s,[key]:value}:s))
  async function submit(e) {
    e.preventDefault()
    const payload={...form,location:form.location||null,deadline:form.deadline||null,application_url:form.application_method==='external'?form.application_url:null}
    if(!admin) delete payload.company_name
    await action.run(async()=>{await api(admin?'/admin/external-opportunities':job?`/opportunities/${job.id}`:'/opportunities',{method:job?'PUT':'POST',body:payload});onDone()})
  }
  return <Panel title={job?'Edit opportunity':admin?'Add external opportunity':'Publish an opportunity'}><form onSubmit={submit}>
    {admin&&<Field label="Employer name" required value={form.company_name} maxLength={200} onChange={e=>change('company_name',e.target.value)}/>}
    <div className="form-grid"><Field label="Job title" required maxLength={200} value={form.title} onChange={e=>change('title',e.target.value)}/><Field label="Location" maxLength={150} value={form.location} onChange={e=>change('location',e.target.value)}/><Field label="Employment type"><select value={form.employment_type} onChange={e=>change('employment_type',e.target.value)}><option>Internship</option><option>Entry-level</option></select></Field><Field label="Workplace"><select value={form.workplace_type} onChange={e=>change('workplace_type',e.target.value)}><option>Hybrid</option><option>Remote</option><option>On-site</option></select></Field><Field label="Deadline (optional)" type="date" value={form.deadline} onChange={e=>change('deadline',e.target.value)}/><Field label="Application method"><select disabled={admin} value={form.application_method} onChange={e=>change('application_method',e.target.value)}><option value="internal">CareerPath</option><option value="external">External website</option></select></Field></div>
    {form.application_method==='external'&&<Field label="Original application URL" type="url" required value={form.application_url} onChange={e=>change('application_url',e.target.value)}/>}
    <Field label="Job description"><textarea required minLength={10} maxLength={12000} rows="5" value={form.description} onChange={e=>change('description',e.target.value)}/></Field>
    <h3>Required and preferred skills</h3><div className="actions"><Field label="Add requirement"><select value={skillId} onChange={e=>setSkillId(e.target.value)}><option value="">Select a skill</option>{catalog.filter(s=>!form.skills.some(c=>c.skill_id===s.id)).map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></Field><button className="outline-button" type="button" disabled={!skillId} onClick={add}>Add requirement</button></div>
    {form.skills.map(s=><div className="requirement-row" key={s.skill_id}><strong>{catalog.find(c=>c.id===s.skill_id)?.name||s.skill_id}</strong><Field label="Requirement"><select value={s.is_required?'required':'preferred'} onChange={e=>updateSkill(s.skill_id,'is_required',e.target.value==='required')}><option value="required">Required</option><option value="preferred">Preferred</option></select></Field><Field label="Importance"><select value={s.importance} onChange={e=>updateSkill(s.skill_id,'importance',Number(e.target.value))}>{[1,2,3,4,5].map(n=><option key={n}>{n}</option>)}</select></Field><button className="danger-button" type="button" onClick={()=>change('skills',form.skills.filter(k=>k.skill_id!==s.skill_id))}>Remove</button></div>)}
    {admin&&<p className="hint">Only publish synthetic listings or manually checked listings you have permission to republish.</p>}
    <Notice error={action.error}/><div className="actions"><button className="primary-button" disabled={!form.skills.length||action.busy}>{job?'Save changes':'Publish opportunity'}</button><button type="button" className="outline-button" onClick={onCancel}>Cancel</button></div>
  </form></Panel>
}

export function ManageJobs({api,admin=false,openApplicants}) {
  const resource=useResource(api,admin?'/opportunities':'/companies/me/opportunities')
  const catalog=useResource(api,'/auth/skills')
  const [editing,setEditing]=useState(null)
  const [showForm,setShowForm]=useState(false)
  const action=useAction()
  function done(){setShowForm(false);setEditing(null);resource.refresh()}
  return <><Heading title="Manage Opportunities" description={admin?'Manage manually curated external listings.':'Publish, edit and close your company listings.'}><button className="primary-button" onClick={()=>{setEditing(null);setShowForm(true)}}>{admin?'Add external listing':'+ New opportunity'}</button></Heading>
    {showForm&&<Load resource={catalog}>{items=><JobForm key={editing?.id||'new'} api={api} catalog={items} job={editing} admin={admin} onDone={done} onCancel={()=>{setShowForm(false);setEditing(null)}}/>}</Load>}
    <Notice error={action.error} message={action.message}/>
    <Load resource={resource}>{items=>items.length?<div className="card-list">{items.map(job=><Panel key={job.id}><div className="section-heading"><div><h2>{job.title}</h2><p>{job.company_name} · {job.location||'No location'}</p></div><span className={`skill-status ${job.is_active?'supported':'missing'}`}>{job.is_active?'Active':'Closed / expired'}</span></div><Tags job={job}/><p className="hint">{job.source_type==='external'?'External listing':'Company listing'} · {job.application_method} application</p><div className="actions">{!admin&&<><button className="outline-button" onClick={()=>{setEditing(job);setShowForm(true);window.scrollTo(0,0)}}>Edit</button><button className="primary-button" onClick={()=>openApplicants(job.id)}>View applicants</button></>}{job.is_active&&<button className="danger-button" disabled={action.busy} onClick={()=>{if(window.confirm('Close this opportunity? New applications will no longer be accepted.'))action.run(async()=>{await api(`${admin?'/admin':''}/opportunities/${job.id}/close`,{method:'PATCH'});resource.refresh()},'Opportunity closed.')}}>Close listing</button>}</div></Panel>)}</div>:<Empty>No opportunities published yet.</Empty>}</Load>
  </>
}

const nextStates={
  applied:['under review','interview','rejected','offer received'],
  submitted:['under review','interview','rejected','offer received'],
  'under review':['interview','rejected','offer received'],
  interview:['rejected','offer received']
}
function ApplicantCard({api,row,refresh}) {
  const {application,candidate,match}=row
  const [status,setStatus]=useState(application.status)
  const [expanded,setExpanded]=useState(false)
  const action=useAction()
  return <Panel><div className="section-heading"><div><h2>{candidate.full_name}</h2><p>{[candidate.university,candidate.degree_program].filter(Boolean).join(' · ')}</p></div><MatchSummary match={match}/></div><p>{match.explanation}</p><p className="hint">Profile alignment is advisory; review the application yourself. Evidence is not independently verified.</p><div className="actions"><Field label="Application status"><select value={status} onChange={e=>setStatus(e.target.value)}>{[application.status,...(nextStates[application.status]||[])].map(s=><option key={s}>{s}</option>)}</select></Field><button className="primary-button" disabled={status===application.status||action.busy} onClick={()=>action.run(async()=>{await api(`/companies/me/applications/${application.id}`,{method:'PATCH',body:{status}});refresh()})}>Update status</button>{application.has_cv&&<button className="outline-button" disabled={action.busy} onClick={()=>action.run(async()=>downloadFile(await api(`/companies/me/applications/${application.id}/cv`,{blob:true}),'candidate-cv.pdf'))}>Download CV</button>}<button className="text-button" onClick={()=>setExpanded(v=>!v)}>{expanded?'Hide evidence':'View evidence'}</button></div><Notice error={action.error}/>{expanded&&<EvidenceMap items={match.evidence_map}/>}</Panel>
}

export function Applicants({api,jobId,onBack}) {
  const resource=useResource(api,`/companies/me/opportunities/${jobId}/applications`)
  return <><button className="text-button back" onClick={onBack}>← Back to opportunities</button><Heading title="Applicants" description="Review submitted applications for this opportunity."/><Load resource={resource}>{items=>items.length?items.map(row=><ApplicantCard key={row.application.id} api={api} row={row} refresh={resource.refresh}/>):<Empty>No internal applications yet.</Empty>}</Load></>
}
