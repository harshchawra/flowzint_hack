import { useState, useEffect } from 'react'
import Login from './pages/Login'
import Sidebar from './components/Sidebar'
import SalesChat from './pages/SalesChat'
import ProductDetail from './pages/ProductDetail'
import { useTheme } from './context/ThemeContext'

function App() {
  const [customer, setCustomer] = useState(null)
  const [activeBot, setActiveBot] = useState('sales')
  const [page, setPage] = useState('chat')
  const [cart, setCart] = useState([])
  const [selectedProduct, setSelectedProduct] = useState(null)
  const { isDark } = useTheme()

  // Load customer from localStorage on startup
  useEffect(() => {
    const saved = localStorage.getItem('flowzint_customer')
    if (saved) {
      setCustomer(JSON.parse(saved))
    }
  }, [])

  const handleLogin = (data) => {
    localStorage.setItem('flowzint_customer', JSON.stringify(data))
    setCustomer(data)
  }

  const handleLogout = () => {
    localStorage.removeItem('flowzint_customer')
    setCustomer(null)
  }

  const addToCart = (product) => {
    setCart(prev => {
      const existing = prev.find(p => p.id === product.id)
      if (existing) {
        return prev.map(p => p.id === product.id
          ? { ...p, quantity: p.quantity + 1 }
          : p
        )
      }
      return [...prev, { ...product, quantity: 1 }]
    })
  }

  if (!customer) {
    return <Login onLogin={handleLogin} />
  }

  return (
    <div className={`flex min-h-screen ${isDark ? 'bg-[#0a0a0a] text-white' : 'bg-white text-black'}`}>
      <Sidebar
        activeBot={activeBot}
        setActiveBot={setActiveBot}
        cartCount={cart.length}
        setPage={setPage}
        onLogout={handleLogout}
      />
      <main className="flex-1 overflow-hidden">
        {page === 'chat' && activeBot === 'sales' && !selectedProduct && (
          <SalesChat
            customer={customer}
            onAddToCart={addToCart}
            onProductClick={setSelectedProduct}
          />
        )}
        {page === 'chat' && activeBot === 'sales' && selectedProduct && (
          <ProductDetail
            product={selectedProduct}
            customer={customer}
            onBack={() => setSelectedProduct(null)}
            onAddToCart={addToCart}
          />
        )}
        {page === 'chat' && activeBot !== 'sales' && (
          <div className="flex items-center justify-center h-screen opacity-30 text-sm">
            {activeBot} bot — coming soon
          </div>
        )}
        {page === 'cart' && (
          <div className="flex items-center justify-center h-screen opacity-30 text-sm">
            Cart — coming soon
          </div>
        )}
        {page === 'orders' && (
          <div className="flex items-center justify-center h-screen opacity-30 text-sm">
            Orders — coming soon
          </div>
        )}
      </main>
    </div>
  )
}

export default App