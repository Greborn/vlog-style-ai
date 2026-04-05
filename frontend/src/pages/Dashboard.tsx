type DashboardProps = {
  onCreateProject: () => void
}

export default function Dashboard({ onCreateProject }: DashboardProps) {
  return (
    <main className="layout">
      <section className="panel">
        <h1>Vlog Style AI</h1>
        <p>本地优先的户外 vlog 风格分析与仿剪助手。</p>
        <button onClick={onCreateProject}>开始新分析</button>
      </section>
    </main>
  )
}
