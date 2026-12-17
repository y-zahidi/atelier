package ma.studentapp

import android.app.Activity
import android.content.Intent
import android.os.Bundle
import android.widget.Button

class CatalogueActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_catalogue)
        findViewById<Button>(R.id.btn_inscription).setOnClickListener { startActivity(Intent(this, FormulaireActivity::class.java)) }
        findViewById<Button>(R.id.btn_retour).setOnClickListener { finish() }
    }
}
