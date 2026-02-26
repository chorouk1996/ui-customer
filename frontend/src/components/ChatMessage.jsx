import { User, Sparkles } from 'lucide-react'

function ChatMessage({ message }) {
  const isUser = message.role === 'user'
  
  return (
    <div className={`flex items-start gap-3 ${isUser ? 'flex-row-reverse' : ''}`}>
      {/* Avatar */}
      <div className={`w-8 h-8 rounded-full flex items-center justify-center flex-shrink-0 ${
        isUser 
          ? 'bg-gray-700' 
          : 'bg-gradient-to-r from-indigo-500 to-purple-600'
      }`}>
        {isUser ? (
          <User className="w-4 h-4 text-white" />
        ) : (
          <Sparkles className="w-4 h-4 text-white" />
        )}
      </div>
      
      {/* Message bubble */}
      <div className={`max-w-[75%] ${
        isUser 
          ? 'bg-gray-700 text-white rounded-2xl rounded-tr-none' 
          : message.isError 
            ? 'bg-red-50 text-red-800 rounded-2xl rounded-tl-none border border-red-200'
            : 'bg-gray-100 text-gray-800 rounded-2xl rounded-tl-none'
      } px-4 py-3`}>
        <div className="whitespace-pre-wrap text-sm leading-relaxed">
          {message.content}
        </div>
        <div className={`text-xs mt-2 ${
          isUser ? 'text-gray-400' : 'text-gray-500'
        }`}>
          {new Date(message.timestamp).toLocaleTimeString('fr-FR', {
            hour: '2-digit',
            minute: '2-digit'
          })}
        </div>
      </div>
    </div>
  )
}

export default ChatMessage
