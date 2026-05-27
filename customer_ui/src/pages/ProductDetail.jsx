import { useState, useEffect, useRef } from 'react'
import { ArrowLeft, Plus } from 'lucide-react'
import { useTheme } from '../context/ThemeContext'
import axios from 'axios'

export default function ProductDetail({ product, customer, onBack, onAddToCart }) {
  const { isDark } = useTheme()
  const [messages, setMessages] = useState([])
  const [input, setInput] = useState('')
  const [orderPlaced, setOrderPlaced] = useState(false)
  const [flowState, setFlowState] = useState('idle')
  const [pendingAddress, setPendingAddress] = useState(null)
  const bottomRef = useRef(null)

  const bg = isDark ? 'bg-[#0a0a0a] text-white' : 'bg-white text-black'
  const cardBg = isDark ? 'bg-[#111111] border-white/10' : 'bg-[#f9f9f9] border-black/10'
  const inputBg = isDark ? 'bg-[#111111] border-white/10 text-white' : 'bg-[#f5f5f5] border-black/10 text-black'

  const addBot = (content) => setMessages(prev => [...prev, { role: 'bot', content }])
  const addUser = (content) => setMessages(prev => [...prev, { role: 'user', content }])

  useEffect(() => {
    setMessages([{
      role: 'bot',
      content: `You're looking at ${product.title} — ₹${product.price}. Ask me anything or click Buy Now to order!`
    }])
  }, [product])

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleBuyNow = () => {
    if (flowState !== 'idle') return
    const savedLocation = customer.location
    if (savedLocation) {
      addBot(`Deliver to ${savedLocation}? Reply yes to confirm or type a new address.`)
      setPendingAddress(savedLocation)
      setFlowState('awaiting_confirmation')
    } else {
      addBot('Please enter your delivery address (street, city, pincode):')
      setFlowState('awaiting_address')
    }
  }

  const parseAddress = (text) => {
  const pinMatch = text.match(/\b\d{6}\b/)
  const pincode = pinMatch ? pinMatch[0] : '000000'
  const withoutPin = text.replace(pincode, '').trim()
  const parts = withoutPin.split(/,|\s{2,}/).map(s => s.trim()).filter(Boolean)
  
  return {
    address: parts[0] || text,
    city: parts[1] || parts[0] || 'Unknown',
    pincode,
  }
}

  const placeOrder = async (addressText) => {
    addBot('Placing your order with COD payment...')
    try {
      const { address, city, pincode } = parseAddress(addressText)
      const res = await axios.post(
        'http://localhost:8000/api/v1/orders/place',
        {
          customer_id: customer.customer_id,
          product_id: product.id,
          product_title: product.title,
          product_price: product.price,
          quantity: 1,
          address,
          city,
          pincode,
          payment_method: 'COD',
        }
      )
      setOrderPlaced(true)
      setFlowState('done')
      setMessages(prev => [...prev, { role: 'order', order: res.data }])
    } catch (err) {
      addBot('Something went wrong. Please try again.')
      setFlowState('idle')
    }
  }

  const handleSend = async () => {
    if (!input.trim()) return
    const text = input.trim()
    setInput('')
    addUser(text)

    if (flowState === 'awaiting_address') {
      setPendingAddress(text)
      addBot(`Deliver to: ${text} with COD payment. Confirm? (yes / no)`)
      setFlowState('awaiting_confirmation')
      return
    }

    if (flowState === 'awaiting_confirmation') {
      if (text.toLowerCase().includes('yes')) {
        await placeOrder(pendingAddress)
      } else {
        addBot('Please enter your delivery address:')
        setFlowState('awaiting_address')
        setPendingAddress(null)
      }
      return
    }

    // idle state — product question
    addBot(`Good question! ${product.title} — ₹${product.price}. ${product.description}`)
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className={`flex flex-col h-screen ${bg}`}>

      {/* Header */}
      <div className={`flex items-center gap-4 px-6 py-4 border-b ${isDark ? 'border-white/10' : 'border-black/10'}`}>
        <button
          onClick={onBack}
          className="flex items-center gap-2 text-sm opacity-60 hover:opacity-100 transition-opacity"
        >
          <ArrowLeft size={16} />
          Back
        </button>
        <span className="text-sm opacity-40">|</span>
        <span className="text-sm opacity-60 truncate">{product.title}</span>
      </div>

      {/* Content */}
      <div className="flex-1 overflow-y-auto px-6 py-6 space-y-4">

        {/* Product card */}
        <div className={`${cardBg} border rounded-2xl p-4 flex gap-6`}>
          <div className="w-32 h-32 bg-white rounded-xl overflow-hidden shrink-0">
            <img
              src={product.image}
              alt={product.title}
              className="w-full h-full object-contain p-2"
            />
          </div>
          <div className="flex-1 space-y-2">
            <p className="font-semibold text-base leading-tight">{product.title}</p>
            <p className="text-2xl font-bold text-blue-400">₹{product.price}</p>
            <p className="text-xs opacity-50 line-clamp-2">{product.description}</p>
            <div className="flex gap-2 pt-1">
              <button
                onClick={handleBuyNow}
                disabled={orderPlaced || flowState !== 'idle'}
                className="bg-blue-600 hover:bg-blue-500 disabled:opacity-40 text-white text-xs px-4 py-2 rounded-lg transition-colors"
              >
                {orderPlaced ? 'Ordered ✓' : 'Buy Now'}
              </button>
              <button
                onClick={() => onAddToCart(product)}
                className={`${cardBg} border hover:border-blue-500/50 text-xs px-4 py-2 rounded-lg transition-colors flex items-center gap-1`}
              >
                <Plus size={10} />
                Add to Cart
              </button>
            </div>
          </div>
        </div>

        {/* Messages */}
        {messages.map((msg, i) => (
          <div key={i}>
            {msg.role === 'user' && (
              <div className="flex justify-end">
                <div className="bg-blue-600 text-white px-4 py-2.5 rounded-2xl rounded-tr-sm text-sm max-w-sm">
                  {msg.content}
                </div>
              </div>
            )}
            {msg.role === 'bot' && (
              <div className="flex justify-start">
                <div className={`${cardBg} border px-4 py-2.5 rounded-2xl rounded-tl-sm text-sm max-w-sm`}>
                  {msg.content}
                </div>
              </div>
            )}
            {msg.role === 'order' && (
              <div className="border border-blue-500/30 bg-blue-600/10 rounded-xl p-4 text-sm space-y-1">
                <p className="text-blue-400 font-semibold">🎉 Order Placed!</p>
                <p className="opacity-70">Order ID: {msg.order.order_id}</p>
                <p className="opacity-70">Product: {msg.order.product_title}</p>
                <p className="opacity-70">Price: ₹{msg.order.product_price}</p>
                <p className="opacity-70">Delivery: {msg.order.delivery_address}, {msg.order.city}</p>
                <p className="opacity-70">Payment: {msg.order.payment_method}</p>
                <p className="opacity-70">ETA: {msg.order.estimated_delivery}</p>
              </div>
            )}
          </div>
        ))}

        <div ref={bottomRef} />
      </div>

      {/* Input */}
      <div className={`px-6 py-4 border-t ${isDark ? 'border-white/10' : 'border-black/10'}`}>
        <div className={`flex items-center gap-2 border rounded-xl px-4 py-3 ${inputBg}`}>
          <input
            type="text"
            value={input}
            onChange={e => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder={
              flowState === 'awaiting_address' ? 'Enter delivery address...' :
              flowState === 'awaiting_confirmation' ? 'Type yes to confirm...' :
              'Ask about this product...'
            }
            className="flex-1 bg-transparent text-sm outline-none"
          />
          <button
            onClick={handleSend}
            disabled={!input.trim()}
            className="text-blue-500 hover:text-blue-400 disabled:opacity-30 transition-colors"
          >
            <svg xmlns="http://www.w3.org/2000/svg" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="22" y1="2" x2="11" y2="13"/>
              <polygon points="22 2 15 22 11 13 2 9 22 2"/>
            </svg>
          </button>
        </div>
      </div>
    </div>
  )
}