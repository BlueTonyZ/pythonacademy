select d.nome, d.cognome, d.stipendio, dip.nome_reparto, dip.sede
from DIPENDENTE d
inner join DIPARTIMENTO dip on d.id_dipartimento = dip.id_dipartimento
order by dip.nome_reparto, d.cognome;

select dip.nome_reparto, count(d.id_dipendente) as numero_dipendenti
from DIPARTIMENTO dip
left join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
group by dip.id_dipartimento, dip.nome_reparto
order by numero_dipendenti desc;

select dip.*
from DIPARTIMENTO dip
left join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
where d.id_dipendente is null;

select d.nome, d.cognome, d.stipendio, dip.nome_reparto
from DIPENDENTE d
inner join DIPARTIMENTO dip on d.id_dipartimento = dip.id_dipartimento
where d.stipendio > 2500.00
order by d.stipendio desc;

select dip.nome_reparto,
       coalesce(round(avg(d.stipendio)::numeric, 2), 0) as stipendio_medio
from DIPARTIMENTO dip
left join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
group by dip.id_dipartimento, dip.nome_reparto
order by stipendio_medio desc;

select dip.nome_reparto,
       coalesce(sum(d.stipendio), 0) as spesa_totale_stipendi,
       coalesce(dip.budget, 0) as budget,
       coalesce(dip.budget, 0) - coalesce(sum(d.stipendio), 0) as differenza
from DIPARTIMENTO dip
left join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
group by dip.id_dipartimento, dip.nome_reparto, dip.budget
order by spesa_totale_stipendi desc;

select dip.nome_reparto,
       max(d.stipendio) as stipendio_max,
       min(d.stipendio) as stipendio_min
from DIPARTIMENTO dip
inner join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
group by dip.id_dipartimento, dip.nome_reparto;

select dip.nome_reparto,
       count(d.id_dipendente) as numero_dipendenti,
       sum(d.stipendio) as spesa_totale
from DIPARTIMENTO dip
inner join DIPENDENTE d on d.id_dipartimento = dip.id_dipartimento
group by dip.id_dipartimento, dip.nome_reparto
having count(d.id_dipendente) > 10
    or sum(d.stipendio) > 25000;

select * from DIPENDENTE
where data_assunzione = (select max(data_assunzione) from DIPENDENTE);

select d.nome, d.cognome, d.stipendio, dip.nome_reparto
from DIPENDENTE d
inner join DIPARTIMENTO dip on d.id_dipartimento = dip.id_dipartimento
where d.stipendio > (
    select avg(d2.stipendio)
    from DIPENDENTE d2
    where d2.id_dipartimento = d.id_dipartimento
)
order by dip.nome_reparto, d.stipendio desc;

select nome, cognome, stipendio,
       case
           when stipendio < 2000 then 'Bassa'
           when stipendio < 3000 then 'Media'
           else 'Alta'
       end as fascia_stipendio
from DIPENDENTE
order by stipendio desc;

select nome, cognome, data_assunzione,
       extract(year from age(current_date, data_assunzione)) as anni_anzianita
from DIPENDENTE
where data_assunzione is not null
order by data_assunzione;
