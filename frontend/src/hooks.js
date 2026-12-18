import { useState, useEffect, useCallback } from 'react'

export function useResource(api, path) {
  const [state, setState] = useState(null)
  const [version, setVersion] = useState(0)

  const refresh = useCallback(
    () => setVersion(n => n + 1),
    []
  )

  useEffect(() => {
    let active = true

    if (!path) return

    api(path)
      .then(data => {
        if (active) {
          setState({
            api,
            path,
            version,
            data,
            error: ''
          })
        }
      })
      .catch(err => {
        if (active) {
          setState({
            api,
            path,
            version,
            data: null,
            error: err.message
          })
        }
      })

    return () => {
      active = false
    }
  }, [api, path, version])

  const current =
    state?.api === api &&
    state?.path === path &&
    state?.version === version

  return {
    data: current ? state.data : null,
    error: current ? state.error : '',
    loading: Boolean(path) && !current,
    refresh
  }
}

export function useAction() {
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const [message, setMessage] = useState('')

  async function run(action, success = '') {
    setBusy(true)
    setError('')
    setMessage('')

    try {
      const result = await action()
      setMessage(success)
      return result
    } catch (err) {
      setError(err.message)
      return undefined
    } finally {
      setBusy(false)
    }
  }

  return { busy, error, message, run }
}