import { useState } from 'react'
import { ChevronDown, ChevronRight, Wrench, CheckCircle, XCircle } from 'lucide-react'

function ToolCallDisplay({ toolCalls }) {
  const [isExpanded, setIsExpanded] = useState(false)

  if (!toolCalls || toolCalls.length === 0) return null

  return (
    <div className="ml-11 mt-2">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="flex items-center gap-2 text-xs text-gray-500 hover:text-gray-700 transition-colors"
      >
        {isExpanded ? (
          <ChevronDown className="w-3 h-3" />
        ) : (
          <ChevronRight className="w-3 h-3" />
        )}
        <Wrench className="w-3 h-3" />
        <span>{toolCalls.length} outil{toolCalls.length > 1 ? 's' : ''} utilisé{toolCalls.length > 1 ? 's' : ''}</span>
      </button>
      
      {isExpanded && (
        <div className="mt-2 space-y-2">
          {toolCalls.map((call, index) => (
            <div 
              key={index}
              className="bg-gray-50 border border-gray-200 rounded-lg p-3 text-xs"
            >
              <div className="flex items-center gap-2 mb-2">
                {call.result?.success ? (
                  <CheckCircle className="w-4 h-4 text-green-500" />
                ) : (
                  <XCircle className="w-4 h-4 text-red-500" />
                )}
                <span className="font-medium text-gray-700">{call.function}</span>
              </div>
              
              {call.arguments && Object.keys(call.arguments).length > 0 && (
                <div className="mb-2">
                  <span className="text-gray-500">Arguments:</span>
                  <pre className="mt-1 p-2 bg-white rounded border text-gray-600 overflow-x-auto">
                    {JSON.stringify(call.arguments, null, 2)}
                  </pre>
                </div>
              )}
              
              {call.result?.data && (
                <div>
                  <span className="text-gray-500">Résultat:</span>
                  <pre className="mt-1 p-2 bg-white rounded border text-gray-600 overflow-x-auto max-h-40">
                    {JSON.stringify(call.result.data, null, 2)}
                  </pre>
                </div>
              )}
              
              {call.result?.error && (
                <div className="text-red-600 mt-1">
                  Erreur: {call.result.error}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

export default ToolCallDisplay
