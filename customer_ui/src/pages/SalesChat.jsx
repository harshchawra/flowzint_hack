import { useState, useEffect, useRef } from 'react'
import { Send, Plus } from 'lucide-react'
import axios from 'axios'
import useWebSocket from '../hooks/useWebSocket'
import { useTheme } from '../context/ThemeContext'

export default function SalesChat({ customer, onAddToCart, onProductClick }) {
  const { isDark } = useTheme()
  const { connected, lastMessage, sendMessage } = useWebSocket(customer.customer_id)

  const [blocks, setBlocks] = useState([])
  const [input, setInput] = useState('')
  const [products, setProducts] = useState([])
  const [phase, setPhase] = useState('typing')
  // phases: 'typing' → 'cards'
  const [welcomeText, setWelcomeText] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const bottomRef = useRef(null)
  const lastProduct = useRef(null)

  const welcomeMessage = `Welcome back, ${customer.name}! 👋  Here's what's trending right now.`

  // Fetch products on load
  useEffect(() => {
    axios.get('http://localhost:8000/api/v1/products')
      .then(res => setProducts(res.data.products))
      .catch(err => console.error(err))
  }, [])

  // Welcome typing animation
  useEffect(() => {
    if (phase !== 'typing') return
    let i = 0
    const interval = setInterval(() => {
      setWelcomeText(welcomeMessage.slice(0, i + 1))
      i++
      if (i >= welcomeMessage.length) {
        clearInterval(interval)
        // 2 second pause then transition to cards
        setTimeout(() => setPhase('cards'), 2000)
      }
    }, 30)
    return () => clearInterval(interval)
  }, [phase])

  // Handle incoming WebSocket messages
  useEffect(() => {
    if (!lastMessage) return
    setIsLoading(false)
    if (lastMessage.type === 'order_confirmed') {
      setBlocks(prev => [...prev, {
        type: 'order',
        order: lastMessage.order,
      }])
    } else if (lastMessage.type === 'message') {
      setBlocks(prev => [...prev, {
        type: 'bot_message',
        content: lastMessage.message,
      }])
    }
  }, [lastMessage])

  // Auto scroll to bottom
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [blocks, phase, welcomeText])

  const handleSend = () => {
    if (!input.trim() || !connected) return
    const query = input.trim()
    setInput('')
    setIsLoading(true)

    const blockIndex = blocks.length

    setBlocks(prev => [...prev, {
      type: 'query',
      content: query,
      products: [],
      loading: true,
    }])

    sendMessage({
      message: query,
      bot_mode: 'sales',
      last_product: lastProduct.current,
    })

    axios.get(`http://localhost:8000/api/v1/products?query=${encodeURIComponent(query)}`)
      .then(res => {
        setBlocks(prev => prev.map((b, i) =>
          i === blockIndex
            ? { ...b, products: res.data.products, loading: false }
            : b
        ))
      })
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const handleProductClick = (product) => {
    lastProduct.current = product
    onProductClick(product)
    console.log('Product clicked:', product)
  }

  const bg = isDark ? 'bg-[#0a0a0a] text-white' : 'bg-white text-black'
  const cardBg = isDark ? 'bg-[#111111] border-white/10' : 'bg-[#f9f9f9] border-black/10'
  const inputBg = isDark
    ? 'bg-[#111111] border-white/10 text-white'
    : 'bg-[#f5f5f5] border-black/10 text-black'

  return (
    <div className={`flex flex-col h-screen ${bg}`}>

      {/* Scrollable content */}
      <div className="flex-1 overflow-y-auto py-8 space-y-8">

        {/* Phase: typing — centered welcome text */}
        {phase === 'typing' && (
          <div className="flex flex-col items-center justify-center h-full min-h-[60vh]">
            <h1 className="text-2xl font-medium opacity-80 text-center max-w-lg">
              {welcomeText}
              <span className="inline-block w-0.5 h-6 bg-blue-500 ml-1 animate-pulse align-middle" />
            </h1>
          </div>
        )}

        {/* Phase: cards — trending products + conversation */}
        {phase === 'cards' && (
          <>
            {/* Initial trending cards */}
            {blocks.length === 0 && (
              <div className="max-w-4xl mx-auto">
                <p className="text-xs uppercase tracking-widest opacity-40 mb-4">
                  Trending Now
                </p>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  {products.slice(0, 4).map((product, i) => (
                    <div
                      key={product.id}
                      className="opacity-0 translate-y-4 animate-[fadeUp_0.4s_ease_forwards]"
                      style={{ animationDelay: `${i * 100}ms` }}
                    >
                      <ProductCard
                        product={product}
                        onClick={handleProductClick}
                        onAddToCart={onAddToCart}
                        cardBg={cardBg}
                      />
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* Conversation blocks */}
            {blocks.map((block, i) => (
              <div key={i} className="w-full max-w-4xl mx-auto space-y-4 px-4">

                {block.type === 'query' && (
                  <>
                    <div className="flex justify-end w-full">
                      <div className="bg-blue-600 text-white px-4 py-2.5 rounded-2xl rounded-tr-sm text-sm max-w-sm">
                        {block.content}
                      </div>
                    </div>
                    {block.loading ? (
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        {[...Array(4)].map((_, j) => (
                          <div key={j} className={`${cardBg} border rounded-xl h-48 animate-pulse`} />
                        ))}
                      </div>
                    ) : block.products.length > 0 ? (
                      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                        {block.products.map((product, j) => (
                          <ProductCard
                            key={product.id}
                            product={product}
                            onClick={handleProductClick}
                            onAddToCart={onAddToCart}
                            cardBg={cardBg}
                          />
                        ))}
                      </div>
                    ) : null}
                  </>
                )}

                {block.type === 'bot_message' && (
                  <div className="flex justify-start">
                    <div className={`${cardBg} border px-4 py-2.5 rounded-2xl rounded-tl-sm text-sm max-w-md`}>
                      {block.content}
                    </div>
                  </div>
                )}

                {block.type === 'order' && (
                  <div className="border border-blue-500/30 bg-blue-600/10 rounded-xl p-4 text-sm space-y-1">
                    <p className="text-blue-400 font-semibold">🎉 Order Placed!</p>
                    <p className="opacity-70">Order ID: {block.order.order_id}</p>
                    <p className="opacity-70">Product: {block.order.product_title}</p>
                    <p className="opacity-70">Price: ₹{block.order.product_price}</p>
                    <p className="opacity-70">Delivery: {block.order.delivery_address}, {block.order.city}</p>
                    <p className="opacity-70">Payment: {block.order.payment_method}</p>
                    <p className="opacity-70">ETA: {block.order.estimated_delivery}</p>
                  </div>
                )}
              </div>
            ))}

            {/* Bot typing indicator */}
            {isLoading && (
              <div className="max-w-4xl mx-auto">
                <div className={`${cardBg} border inline-flex items-center gap-1.5 px-4 py-2.5 rounded-2xl`}>
                  <span className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                  <span className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                  <span className="w-1.5 h-1.5 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                </div>
              </div>
            )}
          </>
        )}

        <div ref={bottomRef} />
      </div>

      {/* Chat input — slides down when phase changes */}
      <div
        className={`px-8 py-4 border-t transition-all duration-700
          ${isDark ? 'border-white/10' : 'border-black/10'}
          ${phase === 'typing' ? 'translate-y-0 opacity-60' : 'translate-y-0 opacity-100'}
        `}
      >
        <div className="max-w-2xl mx-auto flex items-center gap-3">
          <div className={`flex-1 flex items-center gap-2 border rounded-xl px-4 py-3 ${inputBg}`}>
            <input
              type="text"
              value={input}
              onChange={e => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={connected ? 'Ask me anything or search products...' : 'Connecting...'}
              disabled={!connected || phase === 'typing'}
              className="flex-1 bg-transparent text-sm outline-none"
            />
            <button
              onClick={handleSend}
              disabled={!connected || !input.trim() || phase === 'typing'}
              className="text-blue-500 hover:text-blue-400 disabled:opacity-30 transition-colors"
            >
              <Send size={16} />
            </button>
          </div>
        </div>
        <p className="text-center text-xs opacity-20 mt-2">
          {connected ? '● Connected' : '○ Connecting...'}
        </p>
      </div>
    </div>
  )
}

function ProductCard({ product, onClick, onAddToCart, cardBg }) {
  return (
    <div
      className={`${cardBg} border rounded-xl overflow-hidden cursor-pointer hover:border-blue-500/50 transition-all duration-200 hover:scale-[1.02]`}
      onClick={() => onClick(product)}
    >
      <div className="aspect-square overflow-hidden bg-white">
        <img
          src={product.image}
          alt={product.title}
          className="w-full h-full object-contain p-2"
        />
      </div>
      <div className="p-3 space-y-1">
        <p className="text-xs font-medium leading-tight line-clamp-2 opacity-90">
          {product.title}
        </p>
        <p className="text-sm font-bold text-blue-400">₹{product.price}</p>
        <button
          onClick={e => { e.stopPropagation(); onAddToCart(product) }}
          className="w-full flex items-center justify-center gap-1 bg-blue-600/20 hover:bg-blue-600/40 text-blue-400 text-xs py-1.5 rounded-lg transition-colors mt-1"
        >
          <Plus size={10} />
          Add to Cart
        </button>
      </div>
    </div>
  )
}