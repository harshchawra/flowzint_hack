import { useEffect, useRef, useState } from 'react'

export default function useWebSocket(customerId) {
  const ws = useRef(null)
  const [connected, setConnected] = useState(false)
  const [lastMessage, setLastMessage] = useState(null)

  useEffect(() => {
    if (!customerId) return

    ws.current = new WebSocket(
      `ws://localhost:8000/api/v1/ws/chat/${customerId}`
    )

    ws.current.onopen = () => {
      console.log('WebSocket connected')
      setConnected(true)
    }

    ws.current.onmessage = (event) => {
      const data = JSON.parse(event.data)
      setLastMessage(data)
    }

    ws.current.onclose = () => {
      console.log('WebSocket disconnected')
      setConnected(false)
    }

    return () => {
      ws.current?.close()
    }
  }, [customerId])

  const sendMessage = (data) => {
    if (ws.current && connected) {
      ws.current.send(JSON.stringify(data))
    }
  }

  return { connected, lastMessage, sendMessage }
}