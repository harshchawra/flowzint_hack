import { useState } from 'react'
import {
  MessageCircle, Headphones, Heart, ShoppingCart,
  Package, Settings, User, HelpCircle, Moon, Sun,
  ChevronLeft, ChevronRight
} from 'lucide-react'
import { useTheme } from '../context/ThemeContext'

export default function Sidebar({ activeBot, setActiveBot, cartCount, setPage }) {
  const [collapsed, setCollapsed] = useState(false)
  const { isDark, toggle } = useTheme()

  const bots = [
    { id: 'sales', label: 'Sales Bot', icon: MessageCircle },
    { id: 'support', label: 'Support Bot', icon: Headphones },
    { id: 'care', label: 'Care Bot', icon: Heart },
  ]

  const bottom = [
    { id: 'settings', label: 'Settings', icon: Settings },
    { id: 'account', label: 'Account', icon: User },
    { id: 'help', label: 'Help', icon: HelpCircle },
  ]

  const base = isDark
    ? 'bg-[#111111] border-white/10 text-white'
    : 'bg-[#f5f5f5] border-black/10 text-black'

  const active = 'bg-blue-600/20 text-blue-400 border border-blue-500/30'
  const inactive = isDark
    ? 'text-white/50 hover:text-white hover:bg-white/5'
    : 'text-black/50 hover:text-black hover:bg-black/5'

  return (
    <div className={`
      relative flex flex-col border-r transition-all duration-300
      ${base}
      ${collapsed ? 'w-16' : 'w-56'}
      min-h-screen
    `}>

      {/* Logo */}
      <div className="p-4 flex items-center gap-3 border-b border-inherit">
        <div className="w-7 h-7 rounded-lg bg-blue-600 flex items-center justify-center shrink-0">
          <span className="text-white text-xs font-bold">F</span>
        </div>
        {!collapsed && (
          <span className="font-bold text-sm tracking-wide">FlowZint</span>
        )}
      </div>

      {/* Main nav */}
      <div className="flex-1 p-2 space-y-1 mt-2">

        {/* Bots */}
        {bots.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            onClick={() => { setActiveBot(id); setPage('chat') }}
            className={`
              w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm
              transition-all duration-150 cursor-pointer
              ${activeBot === id ? active : inactive}
              ${collapsed ? 'justify-center' : ''}
            `}
          >
            <Icon size={16} className="shrink-0" />
            {!collapsed && <span>{label}</span>}
          </button>
        ))}

        <div className={`my-3 border-t ${isDark ? 'border-white/10' : 'border-black/10'}`} />

        {/* Cart */}
        <button
          onClick={() => setPage('cart')}
          className={`
            w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm
            transition-all duration-150 cursor-pointer ${inactive}
            ${collapsed ? 'justify-center' : ''}
          `}
        >
          <div className="relative shrink-0">
            <ShoppingCart size={16} />
            {cartCount > 0 && (
              <span className="absolute -top-1.5 -right-1.5 w-3.5 h-3.5 bg-blue-500 rounded-full text-white text-[9px] flex items-center justify-center">
                {cartCount}
              </span>
            )}
          </div>
          {!collapsed && <span>Cart</span>}
        </button>

        {/* Orders */}
        <button
          onClick={() => setPage('orders')}
          className={`
            w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm
            transition-all duration-150 cursor-pointer ${inactive}
            ${collapsed ? 'justify-center' : ''}
          `}
        >
          <Package size={16} className="shrink-0" />
          {!collapsed && <span>Orders</span>}
        </button>
      </div>

      {/* Bottom */}
      <div className={`p-2 space-y-1 border-t ${isDark ? 'border-white/10' : 'border-black/10'}`}>
        {bottom.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={`
              w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm
              transition-all duration-150 cursor-pointer ${inactive}
              ${collapsed ? 'justify-center' : ''}
            `}
          >
            <Icon size={16} className="shrink-0" />
            {!collapsed && <span>{label}</span>}
          </button>
        ))}

        {/* Theme toggle */}
        <button
          onClick={toggle}
          className={`
            w-full flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm
            transition-all duration-150 cursor-pointer ${inactive}
            ${collapsed ? 'justify-center' : ''}
          `}
        >
          {isDark
            ? <Sun size={16} className="shrink-0" />
            : <Moon size={16} className="shrink-0" />}
          {!collapsed && <span>{isDark ? 'Light Mode' : 'Dark Mode'}</span>}
        </button>
      </div>

      {/* Collapse button */}
      <button
        onClick={() => setCollapsed(p => !p)}
        className={`
          absolute -right-3 top-6 w-6 h-6 rounded-full border
          flex items-center justify-center text-xs
          transition-all duration-150 cursor-pointer
          ${isDark
            ? 'bg-[#111111] border-white/20 text-white/50 hover:text-white'
            : 'bg-[#f5f5f5] border-black/20 text-black/50 hover:text-black'}
        `}
      >
        {collapsed ? <ChevronRight size={12} /> : <ChevronLeft size={12} />}
      </button>
    </div>
  )
}