import { useState, useMemo, useCallback } from 'react'
import { createApi } from './api'
import { Field, Notice, Load } from './components'
import { useAction, useResource } from './hooks'
import { Dashboard, Opportunities, JobDetails, Applications, ProfileCV, SkillEvidence, Simulator } from './StudentPages'
import { CompanyDashboard, CompanyProfile, ManageJobs, Applicants } from './CompanyPages'
import './App.css'

const publicApi = createApi()
const TOKEN_KEY = 'careerpath_access_token'

const studentMenu = [
  ['dashboard', '⌂', 'Dashboard'], ['opportunities', '⌕', 'Find Opportunities'],
  ['applications', '▤', 'My Applications'], ['profile', '♧', 'My CV & Profile'],
  ['evidence', '◎', 'Skill Evidence'], ['simulator', '↗', 'Skill Simulator']
]
const companyMenu = [
  ['dashboard', '⌂', 'Dashboard'], ['jobs', '▤', 'Manage Opportunities'],
  ['company-profile', '♧', 'Company Profile']
]
const adminMenu = [['jobs', '▤', 'Manage Opportunities']]

function Authentication({ onLogin, sessionMessage }) {
  const [mode, setMode] = useState('login')
  const [role, setRole] = useState('student')
  const [form, setForm] = useState({ email: '', password: '', name: '' })
  const action = useAction()
  function change(key, value) { setForm(f => ({ ...f, [key]: value })) }
  async function submit(e) {
    e.preventDefault()
    const result = await action.run(async () => {
      if (mode === 'register') {
        await publicApi(role === 'student' ? '/auth/register' : '/companies/register', {
          method: 'POST', body: { email: form.email, password: form.password, [role === 'student' ? 'full_name' : 'company_name']: form.name }
        })
      }
      return publicApi('/auth/login', { method: 'POST', body: { email: form.email, password: form.password } })
    })
    if (result?.access_token) onLogin(result.access_token)
  }
  return <div className="auth-layout">
    <section className="auth-brand"><div className="logo"><span className="logo-icon">✦</span>CareerPath</div><div><h1>Build your next step.</h1><p>Explore internships and early-career opportunities with clear, evidence-based matching.</p></div></section>
    <main className="auth-main"><form className="auth-form" onSubmit={submit}>
      <h1>{mode === 'login' ? 'Welcome back' : 'Create your account'}</h1>
      <p>{mode === 'login' ? 'Sign in to your CareerPath workspace.' : 'Choose your account type to get started.'}</p>
      <Notice error={action.error || sessionMessage}/>
      {mode === 'register' && <><div className="choice-row">{['student','company'].map(r => <button key={r} type="button" className={role === r ? 'primary-button' : 'outline-button'} onClick={() => setRole(r)}>{r === 'student' ? 'Student' : 'Company'}</button>)}</div><Field label={role === 'student' ? 'Full name' : 'Company name'} required value={form.name} onChange={e => change('name', e.target.value)}/></>}
      <Field label="Email address" type="email" required autoComplete="email" value={form.email} onChange={e => change('email', e.target.value)}/>
      <Field label="Password" type="password" required minLength={mode === 'register' ? 8 : undefined} autoComplete={mode === 'register' ? 'new-password' : 'current-password'} value={form.password} onChange={e => change('password', e.target.value)}/>
      <button className="primary-button wide" disabled={action.busy}>{action.busy ? 'Please wait...' : mode === 'login' ? 'Sign in' : 'Create account'}</button>
      <button className="text-button" type="button" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>{mode === 'login' ? 'New to CareerPath? Create an account' : 'Already have an account? Sign in'}</button>
    </form></main>
  </div>
}

function App() {
  const [token, setToken] = useState(() => sessionStorage.getItem(TOKEN_KEY) || '')
  const [sessionMessage, setSessionMessage] = useState('')
  const [activePage, setPage] = useState('dashboard')
  const [jobId, setJobId] = useState(null)
  const [backPage, setBackPage] = useState('opportunities')

  const logout = useCallback(() => {
    sessionStorage.removeItem(TOKEN_KEY)
    setToken('')
    setPage('dashboard')
  }, [])

  const api = useMemo(() => createApi(token, () => {
    setSessionMessage('Your session has expired. Please sign in again.')
    logout()
  }), [token, logout])
  const identity = useResource(api, token ? '/auth/me' : null)
  const user = identity.data
  const page = user?.role === 'admin' && activePage === 'dashboard' ? 'jobs' : activePage
  const company = useResource(api, token && user?.role === 'company' ? '/companies/me' : null)

  function login(value) {
    sessionStorage.setItem(TOKEN_KEY, value)
    setSessionMessage('')
    setPage('dashboard')
    setToken(value)
  }
  function navigate(next) { setPage(next); window.scrollTo(0, 0) }

  function openJob(id, from = 'opportunities') {
    setJobId(id); setBackPage(from); navigate('job')
  }

  if (!token) return <Authentication onLogin={login} sessionMessage={sessionMessage}/>
  if (identity.loading || !user) return <main className="loading-screen"><div className="logo"><span className="logo-icon">✦</span> CareerPath</div><Load resource={identity}>{() => null}</Load>{identity.error && <button className="outline-button" onClick={logout}>Sign out</button>}</main>
  const role = user.role
  const menu = role === 'student' ? studentMenu : role === 'company' ? companyMenu : adminMenu
  const name = user.profile?.full_name || company.data?.company_name || user.email
  const initials = name.trim().split(/\s+/).slice(0, 2).map(word => word[0]).join('').toUpperCase()
  const title = menu.find(item => item[0] === page)?.[2] || (page === 'job' ? 'Opportunity Details' : 'Applicants')
  return <div className="app">
    <aside className="sidebar">
      <button className="logo" onClick={() => navigate(role === 'admin' ? 'jobs' : 'dashboard')}><span className="logo-icon">✦</span> CareerPath</button>
      <nav className="menu-section" aria-label="Main navigation">
        <p className="menu-label">WORKSPACE</p>
        {menu.map(([key, icon, label], i) => <div className="nav-entry" key={key}>
          {role === 'student' && i === 3 && <p className="menu-label secondary-label">MY CAREER</p>}
          <button className={`menu-item ${page === key ? 'active' : ''}`} onClick={() => navigate(key)}><span aria-hidden="true">{icon}</span>{label}</button>
        </div>)}
      </nav>
      <div className="sidebar-bottom"><button className="menu-item" onClick={logout}><span>↪</span>Sign out</button><div className="user-profile"><div className="avatar">{initials}</div><div><strong>{name}</strong><small>{role} account</small></div></div></div>
    </aside>
    <main className="main-content">
      <header className="topbar"><span className="breadcrumb">Workspace / {title}</span><div className="topbar-right"><span>{name}</span><div className="avatar">{initials}</div></div></header>
      {role === 'student' && <>
        {page === 'dashboard' && <Dashboard api={api} user={user} navigate={navigate} openJob={openJob}/>}
        {page === 'opportunities' && <Opportunities api={api} openJob={openJob}/>}
        {page === 'job' && <JobDetails key={jobId} api={api} jobId={jobId} navigate={navigate} onBack={() => navigate(backPage)}/>}
        {page === 'applications' && <Applications api={api} openJob={openJob}/>}
        {page === 'profile' && <ProfileCV api={api} onProfileSaved={identity.refresh}/>}
        {page === 'evidence' && <SkillEvidence api={api}/>}
        {page === 'simulator' && <Simulator api={api} initialJobId={jobId}/>}
      </>}
      {role === 'company' && <>
        {page === 'dashboard' && <CompanyDashboard api={api} navigate={navigate}/>}
        {page === 'jobs' && <ManageJobs api={api} openApplicants={id => { setJobId(id); navigate('applicants') }}/>}
        {page === 'applicants' && <Applicants api={api} jobId={jobId} onBack={() => navigate('jobs')}/>}
        {page === 'company-profile' && <CompanyProfile api={api} onSaved={company.refresh}/>}
      </>}
      {role === 'admin' && page === 'jobs' && <ManageJobs api={api} admin/>}
    </main>
  </div>
}

export default App
