create table if not exists DIPARTIMENTO (
id_dipartimento serial primary key,
nome_reparto varchar(255) unique not null,
sede varchar(255),
budget float
);

create table if not exists DIPENDENTE (
id_dipendente serial primary key,
nome varchar(255) not null,
cognome varchar(255) not null,
email varchar(255) unique not null,
data_assunzione DATE,
stipendio float,
id_dipartimento INT,
    CONSTRAINT fk_dipendente_dipartimento
        FOREIGN KEY (id_dipartimento)
        REFERENCES dipartimento (id_dipartimento)
        ON DELETE CASCADE
);
