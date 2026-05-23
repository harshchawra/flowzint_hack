import { useState } from 'react'
import Login from './pages/Login'
import Sidebar from './components/Sidebar'
import { useTheme } from './context/ThemeContext'

function App() {
  const [customer, setCustomer] = useState(null)
  const [activeBot, setActiveBot] = useState('sales')
  const [page, setPage] = useState('chat')
  const [cartCount, setCartCount] = useState(0)
  const { isDark } = useTheme()

  if (!customer) {
    return <Login onLogin={setCustomer} />
  }

  return (
    <div className={`flex min-h-screen ${isDark ? 'bg-[#0a0a0a] text-white' : 'bg-[#ffffff] text-black'}`}>
      <Sidebar
        activeBot={activeBot}
        setActiveBot={setActiveBot}
        cartCount={cartCount}
        setPage={setPage}
      />
      <main className="flex-1 flex flex-col">
        <p className="text-center mt-20 opacity-40 text-sm">
          {page === 'chat' && `${activeBot} bot — coming soon`}
          {page === 'cart' && 'Cart — coming soon'}
          {page === 'orders' && 'Orders — coming soon'}
        </p>
      </main>
    </div>
  )
}

export default App