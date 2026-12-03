import { useState } from 'react'
import {
  Activity, ArrowDownRight, ArrowRight, ArrowUpRight,
  Atom, Bell, BookOpen, BrainCircuit, CalendarDays,
  CheckCircle2, ChevronDown, Clock3, Command, Flame,
  GraduationCap, LayoutDashboard, Lightbulb, Menu,
  MoreHorizontal, Search, Settings2, ShieldCheck,
  Sparkles, Target, TrendingUp, Trophy, X, Zap,
  CircleHelp,
} from 'lucide-react'
import type { LucideIcon } from 'lucide-react'
import {
  Area, AreaChart, CartesianGrid, ResponsiveContainer,
  Tooltip, XAxis, YAxis, PieChart, Pie, Cell,
} from 'recharts'
import './App.css'

type NavItem = {
  label: string
  icon: LucideIcon
  status?: string
}

const navigation: { title: string; items: NavItem[] }[] = [
  {
    title: 'WORKSPACE',
    items: [
      { label: 'Dashboard', icon: LayoutDashboard },
      { label: 'AI Mentor', icon: BrainCircuit, status: 'Planned' },
      { label: 'Practice Arena', icon: Target, status: 'Planned' },
      { label: 'PYQ Explorer', icon: BookOpen, status: 'Planned' },
      { label: 'Mock Tests', icon: GraduationCap, status: 'Planned' },
    ],
  },
  {
    title: 'ACADEMIC INTELLIGENCE',
    items: [
      { label: 'My Syllabus', icon: Atom, status: 'Planned' },
      { label: 'Mistake Book', icon: ShieldCheck, status: 'Planned' },
      { label: 'Revision Engine', icon: Zap, status: 'Planned' },
      { label: 'Concept Graph', icon: Lightbulb, status: 'Planned' },
    ],
  },
  {
    title: 'PERFORMANCE',
    items: [
      { label: 'Analytics', icon: TrendingUp, status: 'Planned' },
      { label: 'Achievements', icon: Trophy, status: 'Planned' },
    ],
  },
]

const studyData = [
  { day: 'Mon', hours: 5.5, target: 8 },
  { day: 'Tue', hours: 7.2, target: 8 },
  { day: 'Wed', hours: 6.4, target: 8 },
  { day: 'Thu', hours: 8.1, target: 8 },
  { day: 'Fri', hours: 5.8, target: 8 },
  { day: 'Sat', hours: 7.6, target: 8 },
  { day: 'Sun', hours: 4.2, target: 8 },
]

const subjectData = [
  { name: 'Physics', hours: 13, color: '#60a5fa' },
  { name: 'Chemistry', hours: 11, color: '#34d399' },
  { name: 'Mathematics', hours: 9, color: '#a78bfa' },
]

const chapters = [
  { subject: 'PHYSICS', name: 'Work, Power & Energy', progress: 68, color: 'blue' },
  { subject: 'CHEMISTRY', name: 'Chemical Bonding', progress: 92, color: 'green' },
  { subject: 'MATHEMATICS', name: 'Quadratic Equations', progress: 45, color: 'purple' },
]

const activity = [
  { icon: BookOpen, title: 'Notes revision', detail: 'Physics · Work, Power & Energy', time: '09:30 AM', color: 'blue' },
  { icon: Target, title: 'Practice session', detail: 'Chemistry · Chemical Bonding', time: '11:15 AM', color: 'green' },
  { icon: BrainCircuit, title: 'Concept review', detail: 'Mathematics · Quadratics', time: '02:00 PM', color: 'purple' },
]

function App() {
  const [activePage, setActivePage] = useState('Dashboard')
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const [searchOpen, setSearchOpen] = useState(false)
  const [showNotifications, setShowNotifications] = useState(false)

  const dateLabel = new Intl.DateTimeFormat('en-IN', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  }).format(new Date())

  const isDashboard = activePage === 'Dashboard'

  return (
    <div className="app-shell">
      {sidebarOpen && (
        <button
          className="mobile-overlay"
          aria-label="Close navigation"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      <aside className={`sidebar ${sidebarOpen ? 'sidebar-open' : ''}`}>
        <div className="brand">
          <div className="brand-mark"><GraduationCap size={23} /></div>
          <div className="brand-copy">
            <span className="brand-name">JEE<span>OS</span></span>
            <span className="brand-caption">INTELLIGENCE SYSTEM</span>
          </div>
          <button className="icon-button mobile-close" onClick={() => setSidebarOpen(false)} aria-label="Close menu">
            <X size={18} />
          </button>
        </div>

        <div className="workspace-select">
          <div className="workspace-avatar">J</div>
          <div className="workspace-copy">
            <strong>JEE 2028</strong>
            <span>Personal workspace</span>
          </div>
          <ChevronDown size={15} className="muted-icon" />
        </div>

        <nav className="sidebar-nav">
          {navigation.map((group) => (
            <div className="nav-group" key={group.title}>
              <p className="nav-heading">{group.title}</p>
              {group.items.map((item) => {
                const Icon = item.icon
                return (
                  <button
                    key={item.label}
                    className={`nav-item ${activePage === item.label ? 'nav-active' : ''}`}
                    onClick={() => {
                      setActivePage(item.label)
                      setSidebarOpen(false)
                    }}
                  >
                    <Icon size={17} strokeWidth={1.8} />
                    <span>{item.label}</span>
                    {item.status && <span className="nav-status">{item.status}</span>}
                    {activePage === item.label && <span className="active-indicator" />}
                  </button>
                )
              })}
            </div>
          ))}
        </nav>

        <div className="sidebar-bottom">
          <div className="goal-card">
            <div className="goal-icon"><Trophy size={17} /></div>
            <div>
              <strong>Target: AIR 1</strong>
              <p>JEE Advanced 2028</p>
            </div>
            <Sparkles size={15} className="goal-sparkle" />
          </div>
          <button className="nav-item bottom-link" onClick={() => setActivePage('Settings')}>
            <Settings2 size={17} /><span>Settings</span>
          </button>
          <button className="nav-item bottom-link" onClick={() => setActivePage('Help & Support')}>
            <CircleHelp size={17} /><span>Help & Support</span>
          </button>
          <div className="sidebar-version">JEE OS · FOUNDATION v0.1.0</div>
        </div>
      </aside>

      <main className="main-area">
        <header className="topbar">
          <div className="topbar-left">
            <button className="icon-button menu-toggle" onClick={() => setSidebarOpen(true)} aria-label="Open menu">
              <Menu size={20} />
            </button>
            <div className="breadcrumb">
              <span>JEE OS</span><span className="breadcrumb-slash">/</span>
              <strong>{activePage}</strong>
            </div>
          </div>
          <div className="topbar-actions">
            <button className="search-trigger" onClick={() => setSearchOpen(!searchOpen)}>
              <Search size={15} /><span>Search anything...</span><kbd><Command size={11} /> K</kbd>
            </button>
            <div className="notification-wrap">
              <button className="icon-button notification-button" onClick={() => setShowNotifications(!showNotifications)} aria-label="Notifications">
                <Bell size={18} /><span className="notification-dot" />
              </button>
              {showNotifications && (
                <div className="notification-popover">
                  <strong>Notifications</strong>
                  <p className="empty-notification">You're all caught up. Notifications will appear here.</p>
                </div>
              )}
            </div>
            <div className="profile-avatar" title="Student profile">J</div>
          </div>
        </header>

        {searchOpen && (
          <div className="search-panel">
            <Search size={18} />
            <input autoFocus placeholder="Search chapters, modules, questions..." />
            <button onClick={() => setSearchOpen(false)} aria-label="Close search"><X size={17} /></button>
          </div>
        )}

        <div className="page-content">
          {isDashboard ? (
            <>
              <section className="page-heading">
                <div>
                  <div className="eyebrow"><span className="live-dot" /> YOUR COMMAND CENTER</div>
                  <h1>Good evening<span className="heading-period">.</span></h1>
                  <p className="page-subtitle">Your preparation, organized. Your progress, measurable.</p>
                </div>
                <div className="date-chip"><CalendarDays size={15} />{dateLabel}</div>
              </section>

              <section className="hero-banner">
                <div className="hero-grid" />
                <div className="hero-content">
                  <div className="hero-label"><Sparkles size={13} /> THE 2028 MISSION</div>
                  <h2>Think deeper.<br /><span>Perform better.</span></h2>
                  <p>A structured system for mastering every concept, every question, every exam.</p>
                  <button className="hero-button" onClick={() => setActivePage('My Syllabus')}>
                    Explore your syllabus <ArrowRight size={16} />
                  </button>
                </div>
                <div className="hero-art" aria-hidden="true">
                  <div className="orbit orbit-one" />
                  <div className="orbit orbit-two" />
                  <div className="orbit-core"><Atom size={55} strokeWidth={1.1} /></div>
                  <div className="orbit-node node-one"><Zap size={16} /></div>
                  <div className="orbit-node node-two"><BrainCircuit size={17} /></div>
                  <div className="orbit-node node-three"><Target size={16} /></div>
                </div>
                <div className="hero-corner">01 <span>/ 08</span></div>
              </section>

              <section className="section-block">
                <div className="section-heading">
                  <div>
                    <h3>Performance overview</h3>
                    <p>A snapshot of your academic activity</p>
                  </div>
                  <button className="subtle-button" onClick={() => setActivePage('Analytics')}>
                    View analytics <ArrowRight size={14} />
                  </button>
                </div>

                <div className="stats-grid">
                  <StatCard
                    label="STUDY TIME"
                    value="45.8"
                    unit="hrs"
                    note="This week · Sample data"
                    icon={Clock3}
                    trend="+8.2%"
                    positive
                    accent="blue"
                  />
                  <StatCard
                    label="QUESTIONS PRACTISED"
                    value="186"
                    unit=""
                    note="This week · Sample data"
                    icon={Target}
                    trend="+12.4%"
                    positive
                    accent="green"
                  />
                  <StatCard
                    label="ACCURACY"
                    value="78.5"
                    unit="%"
                    note="Practice sessions · Sample"
                    icon={Activity}
                    trend="-2.1%"
                    positive={false}
                    accent="purple"
                  />
                  <StatCard
                    label="CURRENT STREAK"
                    value="6"
                    unit="days"
                    note="Consecutive study days · Sample"
                    icon={Flame}
                    trend="Active"
                    positive
                    accent="orange"
                  />
                </div>
              </section>

              <section className="analytics-grid">
                <div className="panel study-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Study activity</h3>
                      <p>Daily focused hours this week</p>
                    </div>
                    <button className="period-select">This week <ChevronDown size={14} /></button>
                  </div>
                  <div className="chart-legend">
                    <span><i className="legend-dot legend-blue" /> Study hours</span>
                    <span><i className="legend-dot legend-muted" /> Daily target: 8h</span>
                  </div>
                  <div className="study-chart">
                    <ResponsiveContainer width="100%" height="100%">
                      <AreaChart data={studyData} margin={{ top: 12, right: 8, left: -20, bottom: 0 }}>
                        <defs>
                          <linearGradient id="studyGradient" x1="0" y1="0" x2="0" y2="1">
                            <stop offset="0%" stopColor="#5798f5" stopOpacity={0.28} />
                            <stop offset="95%" stopColor="#5798f5" stopOpacity={0} />
                          </linearGradient>
                        </defs>
                        <CartesianGrid stroke="#202b3b" strokeDasharray="3 5" vertical={false} />
                        <XAxis dataKey="day" axisLine={false} tickLine={false} tick={{ fill: '#77869b', fontSize: 11 }} dy={10} />
                        <YAxis domain={[0, 10]} axisLine={false} tickLine={false} tick={{ fill: '#77869b', fontSize: 11 }} />
                        <Tooltip
                          contentStyle={{ background: '#111c2b', border: '1px solid #29374a', borderRadius: 10, color: '#e8eef8', fontSize: 12 }}
                          formatter={(value) => [`${value} hours`, 'Study time']}
                        />
                        <Area type="monotone" dataKey="hours" stroke="#64a5ff" strokeWidth={2.5} fill="url(#studyGradient)" activeDot={{ r: 5, fill: '#64a5ff', stroke: '#101a29', strokeWidth: 3 }} />
                      </AreaChart>
                    </ResponsiveContainer>
                  </div>
                  <div className="chart-footer"><span>Weekly total</span><strong>45.8 hours</strong></div>
                </div>

                <div className="panel subject-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Subject distribution</h3>
                      <p>Time allocation this week</p>
                    </div>
                    <button className="more-button" aria-label="More options"><MoreHorizontal size={19} /></button>
                  </div>
                  <div className="donut-wrap">
                    <ResponsiveContainer width="100%" height="100%">
                      <PieChart>
                        <Pie data={subjectData} dataKey="hours" nameKey="name" innerRadius={66} outerRadius={88} paddingAngle={5} stroke="none" cornerRadius={5}>
                          {subjectData.map((entry) => <Cell key={entry.name} fill={entry.color} />)}
                        </Pie>
                        <Tooltip
                          contentStyle={{ background: '#111c2b', border: '1px solid #29374a', borderRadius: 10, color: '#e8eef8', fontSize: 12 }}
                          formatter={(value) => [`${value} hours`, 'Study time']}
                        />
                      </PieChart>
                    </ResponsiveContainer>
                    <div className="donut-center"><strong>33h</strong><span>Total tracked</span></div>
                  </div>
                  <div className="subject-legend">
                    {subjectData.map((subject) => (
                      <div className="subject-row" key={subject.name}>
                        <span className="subject-name"><i style={{ background: subject.color }} />{subject.name}</span>
                        <strong>{subject.hours}h</strong>
                      </div>
                    ))}
                  </div>
                </div>
              </section>

              <section className="bottom-grid">
                <div className="panel mastery-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Chapter mastery</h3>
                      <p>Illustrative chapter progress</p>
                    </div>
                    <button className="text-link" onClick={() => setActivePage('My Syllabus')}>All chapters <ArrowRight size={14} /></button>
                  </div>
                  <div className="chapter-list">
                    {chapters.map((chapter) => (
                      <div className="chapter-item" key={chapter.name}>
                        <div className="chapter-top">
                          <div>
                            <span className={`chapter-subject ${chapter.color}`}>{chapter.subject}</span>
                            <strong>{chapter.name}</strong>
                          </div>
                          <span className="chapter-percent">{chapter.progress}%</span>
                        </div>
                        <div className="progress-track">
                          <div className={`progress-fill ${chapter.color}`} style={{ width: `${chapter.progress}%` }} />
                        </div>
                      </div>
                    ))}
                  </div>
                  <div className="demo-disclaimer"><ShieldCheck size={13} /> Sample values — not actual student records</div>
                </div>

                <div className="panel activity-panel">
                  <div className="panel-heading">
                    <div>
                      <h3>Recent activity</h3>
                      <p>Latest learning sessions</p>
                    </div>
                    <button className="more-button" aria-label="Activity options"><MoreHorizontal size={19} /></button>
                  </div>
                  <div className="activity-list">
                    {activity.map((item) => {
                      const Icon = item.icon
                      return (
                        <div className="activity-item" key={item.title}>
                          <div className={`activity-icon ${item.color}`}><Icon size={16} /></div>
                          <div className="activity-copy"><strong>{item.title}</strong><span>{item.detail}</span></div>
                          <time>{item.time}</time>
                        </div>
                      )
                    })}
                  </div>
                  <div className="activity-footer"><span>Illustrative activity feed</span><CheckCircle2 size={14} /></div>
                </div>
              </section>

              <section className="insight-banner">
                <div className="insight-icon"><BrainCircuit size={21} /></div>
                <div className="insight-copy">
                  <strong>Academic Intelligence is being built</strong>
                  <p>Your future AI Mentor will connect concepts, detect weak areas and verify solutions.</p>
                </div>
                <span className="coming-soon">FOUNDATION PHASE</span>
              </section>
            </>
          ) : (
            <section className="module-placeholder">
              <div className="placeholder-icon"><BrainCircuit size={27} /></div>
              <span className="eyebrow">JEE OS MODULE</span>
              <h1>{activePage}<span className="heading-period">.</span></h1>
              <p>This module is part of the JEE OS architecture. Its implementation will be added in a later development phase.</p>
              <div className="placeholder-status"><span /> Planned — not yet implemented</div>
              <button className="hero-button" onClick={() => setActivePage('Dashboard')}>Back to dashboard <ArrowRight size={16} /></button>
            </section>
          )}

          <footer className="page-footer">
            <span>JEE OS <b>2028</b> · PERSONAL ACADEMIC SYSTEM</span>
            <span><i /> LOCAL-FIRST ARCHITECTURE · FOUNDATION BUILD</span>
          </footer>
        </div>
      </main>
    </div>
  )
}

function StatCard({
  label, value, unit, note, icon: Icon, trend, positive, accent,
}: {
  label: string
  value: string
  unit: string
  note: string
  icon: LucideIcon
  trend: string
  positive: boolean
  accent: string
}) {
  return (
    <div className="stat-card">
      <div className="stat-top">
        <span>{label}</span>
        <div className={`stat-icon ${accent}`}><Icon size={17} /></div>
      </div>
      <div className="stat-value">{value}<span>{unit}</span></div>
      <div className="stat-bottom">
        <span className="stat-note">{note}</span>
        <span className={`stat-trend ${positive ? 'trend-up' : 'trend-down'}`}>
          {positive ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}
          {trend}
        </span>
      </div>
    </div>
  )
}

export default App
