import { FormEvent, useState } from 'react'

type ImportFormProps = {
  onSubmit: (sourceValue: string) => Promise<void>
  disabled?: boolean
}

function isLikelyUrl(value: string) {
  return /^https?:\/\//i.test(value)
}

export function ImportForm({ onSubmit, disabled = false }: ImportFormProps) {
  const [sourceValue, setSourceValue] = useState('')

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const trimmedValue = sourceValue.trim()
    if (!trimmedValue) {
      return
    }
    if (trimmedValue.includes('://') && !isLikelyUrl(trimmedValue)) {
      return
    }
    await onSubmit(trimmedValue)
  }

  return (
    <form onSubmit={handleSubmit} className="card-list">
      <h2>导入参考片</h2>
      <input
        value={sourceValue}
        onChange={(event) => setSourceValue(event.target.value)}
        placeholder="输入参考视频链接或本地文件路径"
        disabled={disabled}
      />
      <p style={{ margin: 0, opacity: 0.72, fontSize: 13 }}>支持 http/https 视频链接；本地路径仍可直接分析。</p>
      <button type="submit" disabled={disabled}>
        开始分析
      </button>
    </form>
  )
}
