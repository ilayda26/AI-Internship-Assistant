import { safeUrl } from './api'

export function Notice({ error, message }) {
  return <>{error && <p className="notice error" role="alert">{error}</p>}{message && <p className="notice success" role="status">{message}</p>}</>
}

export function Load({ resource, children }) {
  if (resource.loading) return <p className="empty-results" role="status">Loading...</p>
  if (resource.error) return <div className="notice error" role="alert">{resource.error} <button className="text-button" onClick={resource.refresh}>Retry</button></div>
  if (resource.data === null) return null
  return children(resource.data)
}

export function Heading({ title, description, children }) {
  return <header className="page-heading"><div><h1>{title}</h1>{description && <p>{description}</p>}</div>{children && <div className="actions">{children}</div>}</header>
}

export function Panel({ title, children, className='' }) {
  return <section className={`panel ${className}`}>{title && <h2>{title}</h2>}{children}</section>
}

export function Empty({ children }) {
  return <div className="empty-results">{children}</div>
}

export function Field({ label, children, ...props }) {
  return <label className="field"><span>{label}</span>{children || <input {...props} />}</label>
}

export function ExternalLink({ url, children, ...props }) {
  const href = safeUrl(url)
  return href ? <a href={href} target="_blank" rel="noopener noreferrer" {...props}>{children}</a> : null
}

export function Tags({ job }) {
  return <div className="job-tags">{[job.employment_type, job.workplace_type, ...job.skills.map(s => s.name)].filter(Boolean).map((label, i) => <span key={i}>{label}</span>)}</div>
}

export function MatchSummary({ match }) {
  return <div className="match-info"><strong>{match ? `${match.score}%` : '—'}</strong><span>Profile match</span>{match && <span className="match-level">{match.level}</span>}</div>
}

const labels = {
  evidence_supported: 'Supporting evidence',
  'Evidence supported': 'Supporting evidence',
  self_reported: 'Self-reported',
  'Self-reported': 'Self-reported',
  missing_information: 'Missing information',
  hypothetical: 'Hypothetical skill'
}

export function EvidenceStatus({ status }) {
  const kind = ['evidence_supported', 'Evidence supported'].includes(status) ? 'supported' : ['missing_information'].includes(status) ? 'missing' : 'reported'
  return <span className={`skill-status ${kind}`}>{labels[status] || status}</span>
}

export function EvidenceMap({ items }) {
  if (!items.length) return <Empty>No skill requirements listed.</Empty>
  return <div className="skill-list">{items.map(item => <article className="evidence-item" key={item.skill_id}>
    <div className="skill-row"><div className="skill-symbol">{item.name[0]}</div><div className="skill-details"><strong>{item.name}</strong><span>{item.is_required ? 'Required' : 'Preferred'}</span></div><EvidenceStatus status={item.status}/></div>
    {item.evidence?.map(e => <div className="evidence-detail" key={e.id}><strong>{e.title}</strong><p>{e.evidence_type}{e.description && ` · ${e.description}`}</p><ExternalLink url={e.evidence_url} className="text-button">View evidence ↗</ExternalLink></div>)}
    {item.suggestion && <p className="hint evidence-detail">{item.suggestion}</p>}
  </article>)}</div>
}

export function JobCard({ job, match, onView, onSave, saved, card = false, busy = false }) {
  return <article className={card ? 'find-job-card' : 'opportunity-card'}>
    {card ? <div className="find-job-top"><div className="company-icon">{(job.company_name || 'C')[0].toUpperCase()}</div>{onSave && <button disabled={busy} className={`save-job ${saved ? 'saved' : ''}`} aria-label={saved ? 'Remove saved opportunity' : 'Save opportunity'} onClick={onSave}>{saved ? '♥' : '♡'}</button>}</div> : <div className="company-icon">{(job.company_name || 'C')[0].toUpperCase()}</div>}
    <div className="job-info"><h3>{job.title}</h3><p>{job.company_name || 'Employer not specified'}{job.location && ` · ${job.location}`}</p><Tags job={job}/>
      {card ? <><MatchSummary match={match}/>{match && <div className="find-match-reason"><strong>Why this matches</strong><p>{match.explanation}</p></div>}</> : match && <p className="match-reason">✦ {match.explanation}</p>}
    </div>
    {!card && <MatchSummary match={match}/>}
    <button className="outline-button" onClick={onView}>View {card ? 'details' : 'job'} →</button>
  </article>
}
