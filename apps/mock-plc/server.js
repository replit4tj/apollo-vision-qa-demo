import express from 'express'

const app = express()
const PORT = 9090

app.use(express.json({ limit: '50mb' }))

// Colors for console output
const colors = {
  reset: '\x1b[0m',
  bright: '\x1b[1m',
  red: '\x1b[31m',
  green: '\x1b[32m',
  yellow: '\x1b[33m',
  blue: '\x1b[34m',
  cyan: '\x1b[36m',
}

function log(message, color = colors.reset) {
  console.log(`${color}${message}${colors.reset}`)
}

app.post('/result', (req, res) => {
  const result = req.body

  const timestamp = new Date(result.ts).toLocaleTimeString()
  const resultColor = result.result === 'PASS' ? colors.green : colors.red
  const resultSymbol = result.result === 'PASS' ? '✓' : '✗'

  log('\n' + '='.repeat(80), colors.cyan)
  log(
    `[${timestamp}] ${resultSymbol} ${result.result}`,
    colors.bright + resultColor
  )
  log('='.repeat(80), colors.cyan)

  log(`SKU:          ${result.sku || 'N/A'}`, colors.blue)
  log(`Profile:      ${result.profile_id || 'N/A'}`, colors.blue)
  log(`Marks Found:  ${result.mark_count}`, colors.blue)
  log(`Latency:      ${result.latency_ms.toFixed(1)} ms`, colors.blue)

  if (result.reasons && result.reasons.length > 0) {
    log('\nFailure Reasons:', colors.yellow)
    result.reasons.forEach((reason) => {
      log(`  - ${reason}`, colors.red)
    })
  }

  if (result.per_mark && result.per_mark.length > 0) {
    log('\nMark Details:', colors.yellow)
    result.per_mark.forEach((mark, i) => {
      log(
        `  Mark ${i + 1}: ${mark.color} ${mark.shape} | ` +
          `fill=${mark.fill.toFixed(2)} circ=${mark.circ.toFixed(2)} ` +
          `edge=${mark.edge_cont.toFixed(2)}`,
        colors.cyan
      )
    })
  }

  log('='.repeat(80) + '\n', colors.cyan)

  res.json({ status: 'received' })
})

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', service: 'mock-plc' })
})

app.listen(PORT, '0.0.0.0', () => {
  log(`\n${'='.repeat(80)}`, colors.cyan)
  log(`Mock PLC Webhook Server`, colors.bright + colors.green)
  log(`Listening on http://0.0.0.0:${PORT}`, colors.cyan)
  log(`POST /result - Receive inspection results`, colors.yellow)
  log(`GET /health - Health check`, colors.yellow)
  log(`${'='.repeat(80)}\n`, colors.cyan)
})
