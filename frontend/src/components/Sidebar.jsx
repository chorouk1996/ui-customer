import { useState, useEffect } from 'react'
import { 
  Users, 
  MessageSquare, 
  BarChart3, 
  FileText, 
  Settings,
  ChevronRight,
  UserPlus,
  Search
} from 'lucide-react'
import { customersAPI } from '../services/api'

function Sidebar({ isOpen }) {
  const [customers, setCustomers] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadCustomers()
  }, [])

  const loadCustomers = async () => {
    try {
      const data = await customersAPI.getAll()
      setCustomers(data.slice(0, 5)) // Show only first 5
    } catch (error) {
      console.error('Error loading customers:', error)
    } finally {
      setLoading(false)
    }
  }

  const menuItems = [
    { icon: MessageSquare, label: 'Chat', active: true },
    { icon: Users, label: 'Clients' },
    { icon: BarChart3, label: 'Statistiques' },
    { icon: FileText, label: 'Documents' },
    { icon: Settings, label: 'Paramètres' },
  ]

  const getStatusColor = (status) => {
    switch (status) {
      case 'active': return 'bg-green-500'
      case 'prospect': return 'bg-yellow-500'
      case 'inactive': return 'bg-gray-400'
      case 'churned': return 'bg-red-500'
      default: return 'bg-gray-400'
    }
  }

  if (!isOpen) return null

  return (
    <aside className="w-72 bg-gray-900 text-white flex flex-col">
      {/* Logo */}
      <div className="p-4 border-b border-gray-700">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-xl flex items-center justify-center">
            <Users className="w-6 h-6 text-white" />
          </div>
          <div>
            <h1 className="font-bold text-lg">Customer AI</h1>
            <p className="text-xs text-gray-400">Gestion intelligente</p>
          </div>
        </div>
      </div>

      {/* Navigation */}
      <nav className="p-4 space-y-1">
        {menuItems.map((item, index) => (
          <button
            key={index}
            className={`w-full flex items-center gap-3 px-3 py-2.5 rounded-lg transition-colors ${
              item.active 
                ? 'bg-indigo-600 text-white' 
                : 'text-gray-300 hover:bg-gray-800'
            }`}
          >
            <item.icon className="w-5 h-5" />
            <span>{item.label}</span>
            {item.active && <ChevronRight className="w-4 h-4 ml-auto" />}
          </button>
        ))}
      </nav>

      {/* Quick search */}
      <div className="px-4 mt-2">
        <div className="relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-gray-400" />
          <input
            type="text"
            placeholder="Rechercher..."
            className="w-full bg-gray-800 text-white placeholder-gray-400 pl-10 pr-4 py-2 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-indigo-500"
          />
        </div>
      </div>

      {/* Recent customers */}
      <div className="flex-1 p-4 overflow-y-auto">
        <div className="flex items-center justify-between mb-3">
          <h3 className="text-sm font-medium text-gray-400">Clients récents</h3>
          <button className="text-indigo-400 hover:text-indigo-300 transition-colors">
            <UserPlus className="w-4 h-4" />
          </button>
        </div>
        
        {loading ? (
          <div className="space-y-2">
            {[1, 2, 3].map(i => (
              <div key={i} className="animate-pulse flex items-center gap-3 p-2">
                <div className="w-8 h-8 bg-gray-700 rounded-full"></div>
                <div className="flex-1">
                  <div className="h-3 bg-gray-700 rounded w-3/4 mb-1"></div>
                  <div className="h-2 bg-gray-700 rounded w-1/2"></div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="space-y-1">
            {customers.map((customer) => (
              <button
                key={customer.id}
                className="w-full flex items-center gap-3 p-2 rounded-lg hover:bg-gray-800 transition-colors text-left"
              >
                <div className="w-8 h-8 bg-gradient-to-r from-indigo-500 to-purple-600 rounded-full flex items-center justify-center text-sm font-medium">
                  {customer.name.charAt(0)}
                </div>
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium text-white truncate">
                    {customer.name}
                  </p>
                  <p className="text-xs text-gray-400 truncate">
                    {customer.company || customer.email}
                  </p>
                </div>
                <div className={`w-2 h-2 rounded-full ${getStatusColor(customer.status)}`}></div>
              </button>
            ))}
          </div>
        )}
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-gray-700">
        <div className="flex items-center gap-3">
          <div className="w-8 h-8 bg-gray-700 rounded-full flex items-center justify-center">
            <span className="text-sm">👤</span>
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-white truncate">Utilisateur</p>
            <p className="text-xs text-gray-400">Admin</p>
          </div>
        </div>
      </div>
    </aside>
  )
}

export default Sidebar
