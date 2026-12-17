package ma.studentapp

import android.app.Activity
import android.app.AlertDialog
import android.content.Intent
import android.os.Bundle
import android.widget.Button

class AccueilActivity : Activity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_accueil)
        findViewById<Button>(R.id.btn_filieres).setOnClickListener { startActivity(Intent(this, CatalogueActivity::class.java)) }
        findViewById<Button>(R.id.btn_inscription).setOnClickListener { startActivity(Intent(this, FormulaireActivity::class.java)) }
        findViewById<Button>(R.id.btn_a_propos).setOnClickListener {
            AlertDialog.Builder(this).setTitle(R.string.app_name)
                .setMessage("Application de gestion du profil étudiant.\n\nAtelier Android · CI 2")
                .setPositiveButton("Fermer", null).show()
        }
    }
}
